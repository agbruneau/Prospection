//go:build amd64 && !purego

package arith

import "golang.org/x/sys/cpu"

//go:noescape
func addVV(z, x, y []uint64) (c uint64)

//go:noescape
func subVV(z, x, y []uint64) (c uint64)

//go:noescape
func addVW(z, x []uint64, y uint64) (c uint64)

//go:noescape
func subVW(z, x []uint64, y uint64) (c uint64)

//go:noescape
func shlVU(z, x []uint64, s int) (c uint64)

//go:noescape
func shrVU(z, x []uint64, s int) (c uint64)

//go:noescape
func addMulVVW(z, x []uint64, y uint64) (c uint64)

//go:noescape
func mulAddVWW(z, x []uint64, y, r uint64) (c uint64)

//go:noescape
func addMulVVWBMI2(z, x []uint64, y uint64) (c uint64)

//go:noescape
func addSubVV(sum, diff, x, y []uint64) (c, b uint64)

//go:noescape
func negVV(z, y []uint64, borrow uint64) (b uint64)

func resolveArithKernels(forcePureGo bool) arithKernelTable {
	if forcePureGo {
		return pureGoArithKernels()
	}
	t := arithKernelTable{
		addVV:     addVV,
		subVV:     subVV,
		addVW:     addVW,
		subVW:     subVW,
		shlVU:     shlVU,
		shrVU:     shrVU,
		addMulVVW: addMulVVW,
		mulAddVWW: mulAddVWW,
		addSubVV:  addSubVV,
		negVV:     negVV,
	}
	if cpu.X86.HasBMI2 && cpu.X86.HasADX {
		t.bmi2ADX = true
		t.addMulVVW = addMulVVWBMI2
	}
	return t
}

func basicMulNative(z, x, y []uint64, bmi2 bool) {
	nx, ny := len(x), len(y)
	z[nx] = mulAddVWW(z[:nx], x, y[0], 0)
	if bmi2 {
		for i := 1; i < ny; i++ {
			z[i+nx] = addMulVVWBMI2(z[i:i+nx], x, y[i])
		}
		return
	}
	for i := 1; i < ny; i++ {
		z[i+nx] = addMulVVW(z[i:i+nx], x, y[i])
	}
}

func basicMulAddNative(z, x, y []uint64, bmi2 bool) {
	nx, ny := len(x), len(y)
	if bmi2 {
		for i := range ny {
			if c := addMulVVWBMI2(z[i:i+nx], x, y[i]); c != 0 && i+nx < len(z) {
				addVW(z[i+nx:], z[i+nx:], c)
			}
		}
		return
	}
	for i := range ny {
		if c := addMulVVW(z[i:i+nx], x, y[i]); c != 0 && i+nx < len(z) {
			addVW(z[i+nx:], z[i+nx:], c)
		}
	}
}

func basicSqrCrossNative(t, x []uint64, bmi2 bool) {
	n := len(x)
	t[n] = mulAddVWW(t[1:n], x[1:n], x[0], 0)
	if bmi2 {
		for i := 1; i < n-1; i++ {
			t[i+n] = addMulVVWBMI2(t[2*i+1:i+n], x[i+1:n], x[i])
		}
		return
	}
	for i := 1; i < n-1; i++ {
		t[i+n] = addMulVVW(t[2*i+1:i+n], x[i+1:n], x[i])
	}
}

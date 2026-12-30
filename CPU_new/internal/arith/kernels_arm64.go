//go:build arm64 && !purego

package arith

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
func addSubVV(sum, diff, x, y []uint64) (c, b uint64)

//go:noescape
func negVV(z, y []uint64, borrow uint64) (b uint64)

func resolveArithKernels(forcePureGo bool) arithKernelTable {
	if forcePureGo {
		return pureGoArithKernels()
	}
	return arithKernelTable{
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
}

func basicMulNative(z, x, y []uint64, _ bool) {
	nx, ny := len(x), len(y)
	z[nx] = mulAddVWW(z[:nx], x, y[0], 0)
	for i := 1; i < ny; i++ {
		z[i+nx] = addMulVVW(z[i:i+nx], x, y[i])
	}
}

func basicMulAddNative(z, x, y []uint64, _ bool) {
	nx, ny := len(x), len(y)
	for i := range ny {
		if c := addMulVVW(z[i:i+nx], x, y[i]); c != 0 && i+nx < len(z) {
			addVW(z[i+nx:], z[i+nx:], c)
		}
	}
}

func basicSqrCrossNative(t, x []uint64, _ bool) {
	n := len(x)
	t[n] = mulAddVWW(t[1:n], x[1:n], x[0], 0)
	for i := 1; i < n-1; i++ {
		t[i+n] = addMulVVW(t[2*i+1:i+n], x[i+1:n], x[i])
	}
}

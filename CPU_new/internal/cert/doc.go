// Package cert implements mathematical witnesses, TitanCert serialization,
// and Ed25519 signing/verification over FIBC and LUCC payloads.
package cert

import "github.com/agbruneau/Fib/CPU/internal/fibc"

func smokeBitlen(limbs []uint64) uint64 {
	return fibc.LimbsBitLen(limbs)
}

// ExactBitlen returns the exact bit length of F(n) for small indices.
func ExactBitlen(n uint64) uint64 {
	if n == 0 {
		return 0
	}
	return smokeBitlen([]uint64{n})
}

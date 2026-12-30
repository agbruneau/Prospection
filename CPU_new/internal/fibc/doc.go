// Package fibc implements streaming binary codecs and scientific formatting
// directly over little-endian 64-bit uint64 limb slices.
package fibc

import (
	"math"
	"math/bits"
)

// LimbsBitLen returns the exact bit length of a little-endian uint64 limb slice.
func LimbsBitLen(limbs []uint64) uint64 {
	n := len(limbs)
	for n > 0 && limbs[n-1] == 0 {
		n--
	}
	if n == 0 {
		return 0
	}
	m := n - 1
	topBits := bits.Len64(limbs[m])
	return uint64(m&math.MaxInt)*64 + uint64(topBits&0x7f)
}

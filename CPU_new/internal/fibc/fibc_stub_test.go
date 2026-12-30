package fibc

import "testing"

func TestLimbsBitLenSmoke(t *testing.T) {
	cases := []struct {
		name  string
		limbs []uint64
		want  uint64
	}{
		{name: "nil", limbs: nil, want: 0},
		{name: "empty", limbs: []uint64{}, want: 0},
		{name: "all-zeros", limbs: []uint64{0, 0}, want: 0},
		{name: "one", limbs: []uint64{1}, want: 1},
		{name: "two-limbs", limbs: []uint64{0, 1}, want: 65},
		{name: "high-bit", limbs: []uint64{0, 1 << 63}, want: 128},
		{name: "trailing-zeros", limbs: []uint64{3, 0, 0}, want: 2},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			if got := LimbsBitLen(tc.limbs); got != tc.want {
				t.Fatalf("LimbsBitLen(%v) = %d, want %d", tc.limbs, got, tc.want)
			}
		})
	}
}

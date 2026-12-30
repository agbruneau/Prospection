package cert

import "testing"

func TestExactBitlenSmoke(t *testing.T) {
	cases := []struct {
		in   uint64
		want uint64
	}{
		{in: 0, want: 0},
		{in: 1, want: 1},
		{in: 2, want: 2},
		{in: 255, want: 8},
		{in: 1 << 63, want: 64},
	}
	for _, tc := range cases {
		if got := ExactBitlen(tc.in); got != tc.want {
			t.Fatalf("ExactBitlen(%d) = %d, want %d", tc.in, got, tc.want)
		}
	}
}

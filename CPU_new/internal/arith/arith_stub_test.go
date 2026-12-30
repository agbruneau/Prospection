package arith

import "testing"

func TestEngineSmoke(t *testing.T) {
	eng := NewEngine(EngineConfig{})
	if got := eng.Workers(); got != 1 {
		t.Fatalf("default Workers() = %d, want 1", got)
	}

	eng4 := NewEngine(EngineConfig{Workers: 4})
	if got := eng4.Workers(); got != 4 {
		t.Fatalf("configured Workers() = %d, want 4", got)
	}

	var nilEng *Engine
	if got := nilEng.Workers(); got != 0 {
		t.Fatalf("nil Engine.Workers() = %d, want 0", got)
	}

	n := Nat{1, 2}
	if len(n) != 2 {
		t.Fatalf("unexpected Nat length %d", len(n))
	}
}

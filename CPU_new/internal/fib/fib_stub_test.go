package fib

import (
	"testing"

	"github.com/agbruneau/Fib/CPU/internal/arith"
)

func TestRunnerSmoke(t *testing.T) {
	rDefault := NewRunner(nil)
	if rDefault.Engine() == nil || rDefault.Engine().Workers() != 1 {
		t.Fatalf("expected non-nil default engine with 1 worker, got %v", rDefault.Engine())
	}

	eng := arith.NewEngine(arith.EngineConfig{Workers: 3})
	rCustom := NewRunner(eng)
	if rCustom.Engine() != eng || rCustom.Engine().Workers() != 3 {
		t.Fatalf("expected custom engine with 3 workers")
	}

	var nilRunner *Runner
	if nilRunner.Engine() != nil {
		t.Fatalf("expected nil Engine() on nil Runner")
	}
}

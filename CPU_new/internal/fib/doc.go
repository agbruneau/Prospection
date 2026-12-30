// Package fib provides Fibonacci and Lucas sequence calculators backed by
// an explicit arith.Engine without package-level mutable state.
package fib

import "github.com/agbruneau/Fib/CPU/internal/arith"

// Runner executes sequence calculations using a caller-owned arith.Engine.
type Runner struct {
	eng *arith.Engine
}

// NewRunner returns a Runner bound to eng.
func NewRunner(eng *arith.Engine) *Runner {
	if eng == nil {
		eng = arith.NewEngine(arith.EngineConfig{})
	}
	return &Runner{eng: eng}
}

// Engine returns the underlying arithmetic engine.
func (r *Runner) Engine() *arith.Engine {
	if r == nil {
		return nil
	}
	return r.eng
}

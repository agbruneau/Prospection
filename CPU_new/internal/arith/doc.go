// Derived from github.com/remyoudompheng/bigfft (BSD 3-Clause; see LICENSE in
// this directory), upstream commit 24d4a6f8daec.
// Copyright (c) 2012 The Go Authors. All rights reserved.
//
// Modifications Copyright 2026 André-Guy Bruneau, licensed under Apache-2.0
// (see /LICENSE and /NOTICE).

// Package arith provides native 64-bit limb arithmetic primitives and an
// instance-scoped execution engine without global mutable state.
package arith

// Nat represents an arbitrary-precision unsigned integer as little-endian
// 64-bit limbs.
type Nat []uint64

// EngineConfig configures an arithmetic Engine instance.
type EngineConfig struct {
	Workers int
}

// Engine owns arithmetic execution resources for a single calculation graph.
type Engine struct {
	workers int
}

// NewEngine constructs an Engine from cfg.
func NewEngine(cfg EngineConfig) *Engine {
	workers := cfg.Workers
	if workers < 1 {
		workers = 1
	}
	return &Engine{workers: workers}
}

// Workers returns the configured worker concurrency limit.
func (e *Engine) Workers() int {
	if e == nil {
		return 0
	}
	return e.workers
}

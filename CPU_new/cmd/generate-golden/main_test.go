package main

import "testing"

func TestRunPlaceholder(t *testing.T) {
	if err := run(); err != nil {
		t.Fatalf("run() returned unexpected error: %v", err)
	}
	main()
}

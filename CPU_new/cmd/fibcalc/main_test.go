package main

import (
	"os/exec"
	"strings"
	"testing"
)

func TestBuildMetadataDefaults(t *testing.T) {
	if Version == "" || Commit == "" || BuildDate == "" {
		t.Fatalf("expected non-empty build metadata defaults, got %q %q %q", Version, Commit, BuildDate)
	}
}

func TestMainVersionSubprocess(t *testing.T) {
	if testing.Short() {
		t.Skip("skipping subprocess build in short mode")
	}
	cmd := exec.CommandContext(t.Context(), "go", "run", ".", "--version")
	out, err := cmd.CombinedOutput()
	if err != nil {
		t.Fatalf("go run . --version failed: %v\n%s", err, out)
	}
	text := string(out)
	if !strings.Contains(text, "fibcalc ") || !strings.Contains(text, "Go version: ") {
		t.Fatalf("unexpected --version output:\n%s", text)
	}
}

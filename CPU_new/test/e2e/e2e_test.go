package e2e_test

import (
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
)

func TestE2EPlaceholderBuild(t *testing.T) {
	wd, err := os.Getwd()
	if err != nil {
		t.Fatalf("getwd: %v", err)
	}
	repoRoot := filepath.Clean(filepath.Join(wd, "..", ".."))

	binPath := filepath.Join(t.TempDir(), "fibcalc")
	if runtime.GOOS == "windows" {
		binPath += ".exe"
	}

	buildCmd := exec.CommandContext(t.Context(), "go", "build", "-o", binPath, "./cmd/fibcalc")
	buildCmd.Dir = repoRoot
	if out, buildErr := buildCmd.CombinedOutput(); buildErr != nil {
		t.Fatalf("go build ./cmd/fibcalc failed: %v\n%s", buildErr, out)
	}

	runCmd := exec.CommandContext(t.Context(), binPath, "--version")
	out, runErr := runCmd.CombinedOutput()
	if runErr != nil {
		t.Fatalf("%s --version failed: %v\n%s", binPath, runErr, out)
	}

	text := string(out)
	for _, want := range []string{"fibcalc ", "Commit:", "Built:", "Go version:", "OS/Arch:"} {
		if !strings.Contains(text, want) {
			t.Fatalf("--version output missing %q:\n%s", want, text)
		}
	}
}

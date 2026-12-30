package cli

import (
	"bytes"
	"errors"
	"strings"
	"testing"
)

type failingWriter struct{}

func (failingWriter) Write([]byte) (int, error) {
	return 0, errors.New("write failure")
}

func TestMainAndRunSmoke(t *testing.T) {
	if code := Main([]string{"--version"}, BuildInfo{}); code != 0 {
		t.Fatalf("Main(--version) = %d, want 0", code)
	}

	var out, errBuf bytes.Buffer
	info := BuildInfo{Version: "1.0.0", Commit: "abc1234", BuildDate: "2026-12-30T00:00:00Z"}
	if code := run([]string{"-V"}, info, &out, &errBuf); code != 0 {
		t.Fatalf("run(-V) = %d, stderr=%s", code, errBuf.String())
	}
	for _, want := range []string{"fibcalc 1.0.0", "Commit: abc1234", "Built: 2026-12-30T00:00:00Z", "Go version:", "OS/Arch:"} {
		if !strings.Contains(out.String(), want) {
			t.Fatalf("version output missing %q:\n%s", want, out.String())
		}
	}

	out.Reset()
	errBuf.Reset()
	if code := run([]string{"--help"}, info, &out, &errBuf); code != 0 {
		t.Fatalf("run(--help) = %d, stderr=%s", code, errBuf.String())
	}
	if !strings.Contains(out.String(), "Usage: fibcalc") {
		t.Fatalf("unexpected help output:\n%s", out.String())
	}

	out.Reset()
	errBuf.Reset()
	if code := run([]string{"--", "--version"}, info, &out, &errBuf); code != 0 {
		t.Fatalf("run(-- --version) = %d, stderr=%s", code, errBuf.String())
	}
	if out.Len() != 0 {
		t.Fatalf("expected -- to stop flag scanning, got stdout=%q", out.String())
	}

	if code := run([]string{"-workers=2"}, info, &out, &errBuf); code != 0 {
		t.Fatalf("run(-workers=2) = %d, stderr=%s", code, errBuf.String())
	}

	errBuf.Reset()
	if code := run([]string{"--version"}, info, failingWriter{}, &errBuf); code != 1 {
		t.Fatalf("expected exit 1 on failing stdout for --version, got %d", code)
	}
	errBuf.Reset()
	if code := run([]string{"-h"}, info, failingWriter{}, &errBuf); code != 1 {
		t.Fatalf("expected exit 1 on failing stdout for -h, got %d", code)
	}
}

// Package cli implements command-line parsing, execution orchestration, and
// output formatting for fibcalc.
package cli

import (
	"fmt"
	"io"
	"os"
	"runtime"
	"strings"

	"github.com/agbruneau/Fib/CPU/internal/arith"
	"github.com/agbruneau/Fib/CPU/internal/cert"
	"github.com/agbruneau/Fib/CPU/internal/fib"
	"github.com/agbruneau/Fib/CPU/internal/fibc"
)

// BuildInfo carries version metadata injected at link time.
type BuildInfo struct {
	Version   string
	Commit    string
	BuildDate string
}

// Main executes the fibcalc CLI with args and build metadata, returning a
// POSIX exit status code.
func Main(args []string, info BuildInfo) int {
	return run(args, info, os.Stdout, os.Stderr)
}

func run(args []string, info BuildInfo, stdout, stderr io.Writer) int {
	if hasFlag(args, "--version", "-version", "-V") {
		if err := writeVersion(stdout, info); err != nil {
			_, _ = fmt.Fprintf(stderr, "fibcalc: write version: %v\n", err)
			return 1
		}
		return 0
	}
	if hasFlag(args, "-h", "-help", "--help") {
		if err := writeHelp(stdout); err != nil {
			_, _ = fmt.Fprintf(stderr, "fibcalc: write help: %v\n", err)
			return 1
		}
		return 0
	}
	return runSkeletonCheck(args)
}

func hasFlag(args []string, names ...string) bool {
	for _, arg := range args {
		if arg == "--" {
			return false
		}
		for _, name := range names {
			if arg == name {
				return true
			}
		}
	}
	return false
}

func writeHelp(w io.Writer) error {
	lines := []string{
		"Usage: fibcalc [flags]",
		"Flags:",
		"  -h, --help      Show help information",
		"  -V, --version   Show version information",
	}
	_, err := io.WriteString(w, strings.Join(lines, "\n")+"\n")
	return err
}

func writeVersion(w io.Writer, info BuildInfo) error {
	version := fallbackString(info.Version, "dev")
	commit := fallbackString(info.Commit, "unknown")
	buildDate := fallbackString(info.BuildDate, "unknown")
	lines := []string{
		fmt.Sprintf("fibcalc %s", version),
		fmt.Sprintf("Commit: %s", commit),
		fmt.Sprintf("Built: %s", buildDate),
		fmt.Sprintf("Go version: %s", runtime.Version()),
		fmt.Sprintf("OS/Arch: %s/%s", runtime.GOOS, runtime.GOARCH),
	}
	_, err := io.WriteString(w, strings.Join(lines, "\n")+"\n")
	return err
}

func fallbackString(val, def string) string {
	if val == "" {
		return def
	}
	return val
}

func runSkeletonCheck(args []string) int {
	workers := 1
	if len(args) > 0 && args[0] == "-workers=2" {
		workers = 2
	}
	eng := arith.NewEngine(arith.EngineConfig{Workers: workers})
	runner := fib.NewRunner(eng)
	if runner.Engine() == nil || runner.Engine().Workers() != workers ||
		fibc.LimbsBitLen([]uint64{1}) != 1 || cert.ExactBitlen(1) != 1 {
		return 1
	}
	return 0
}

#!/usr/bin/env python3
"""Run Unicode IdnaTestV2 against idna_linecheck (UTS #46 gate).

Expects `target/idna_linecheck` built (see scripts/build_smoke.sh).
Prints `idna_uts46_ok` on success.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "IdnaTestV2.txt"
BIN = ROOT / "target" / "idna_linecheck"

ESC_U = re.compile(r"\\u([0-9A-Fa-f]{4})")
ESC_X = re.compile(r"\\x\{([0-9A-Fa-f]+)\}")


def unescape(s: str) -> str:
    def u_repl(m: re.Match[str]) -> str:
        return chr(int(m.group(1), 16))

    def x_repl(m: re.Match[str]) -> str:
        return chr(int(m.group(1), 16))

    s = ESC_X.sub(x_repl, s)
    s = ESC_U.sub(u_repl, s)
    return s


def parse_status(col: str) -> list[str] | None:
    """None = inherit; [] = success; nonempty = expect error codes."""
    col = col.strip()
    if col == "":
        return None
    if col == "[]":
        return []
    if col.startswith("[") and col.endswith("]"):
        inner = col[1:-1].strip()
        if not inner:
            return []
        return [p.strip() for p in inner.split(",") if p.strip()]
    return [col]


def expect_error(status: list[str] | None, inherited: list[str]) -> bool:
    st = inherited if status is None else status
    return len(st) > 0


class Linecheck:
    def __init__(self, path: Path) -> None:
        self.proc = subprocess.Popen(
            [str(path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

    def call(self, cmd: str, src: str) -> tuple[bool, str]:
        assert self.proc.stdin and self.proc.stdout
        # Avoid embedded newlines breaking the protocol
        if "\n" in src or "\r" in src or "\t" in src:
            return False, ""
        self.proc.stdin.write(f"{cmd}\t{src}\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            err = self.proc.stderr.read() if self.proc.stderr else ""
            raise RuntimeError(f"linecheck died: {err}")
        line = line.rstrip("\n")
        if line == "ERR":
            return False, ""
        if line.startswith("OK\t"):
            return True, line[3:]
        raise RuntimeError(f"bad reply: {line!r}")

    def close(self) -> None:
        if self.proc.stdin:
            try:
                self.proc.stdin.write("Q\n")
                self.proc.stdin.flush()
            except BrokenPipeError:
                pass
            self.proc.stdin.close()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def main() -> int:
    if not BIN.is_file():
        print(f"missing {BIN}; run scripts/build_smoke.sh first", file=sys.stderr)
        return 2

    lc = Linecheck(BIN)
    passed = 0
    failed = 0
    skipped = 0
    failures: list[str] = []

    try:
        for lineno, line in enumerate(TEST.read_text(encoding="utf-8").splitlines(), 1):
            raw = line.split("#", 1)[0].strip()
            if not raw:
                continue
            parts = [c.strip() for c in raw.split(";")]
            # pad to 7 columns
            while len(parts) < 7:
                parts.append("")
            source = unescape(parts[0])
            to_uni = unescape(parts[1]) if parts[1] else source
            uni_st = parse_status(parts[2])
            to_ascii_n = unescape(parts[3]) if parts[3] else to_uni
            ascii_n_st = parse_status(parts[4])
            to_ascii_t = unescape(parts[5]) if parts[5] else to_ascii_n
            ascii_t_st = parse_status(parts[6])

            uni_err = expect_error(uni_st, [])
            ascii_n_err = expect_error(
                ascii_n_st, uni_st if uni_st is not None else []
            )
            ascii_t_err = expect_error(
                ascii_t_st,
                ascii_n_st
                if ascii_n_st is not None
                else (uni_st if uni_st is not None else []),
            )

            # Skip inputs that break the line protocol
            if any(c in source for c in "\n\r\t"):
                skipped += 1
                continue

            # toUnicode
            ok, got = lc.call("U", source)
            if uni_err:
                if ok:
                    failed += 1
                    failures.append(f"L{lineno} U expect ERR got {got!r} src={source!r}")
                else:
                    passed += 1
            else:
                if not ok or got != to_uni:
                    failed += 1
                    failures.append(
                        f"L{lineno} U want {to_uni!r} got {'ERR' if not ok else got!r} src={source!r}"
                    )
                else:
                    passed += 1

            # toAsciiN
            ok, got = lc.call("A", source)
            if ascii_n_err:
                if ok:
                    failed += 1
                    failures.append(f"L{lineno} A expect ERR got {got!r} src={source!r}")
                else:
                    passed += 1
            else:
                if not ok or got != to_ascii_n:
                    failed += 1
                    failures.append(
                        f"L{lineno} A want {to_ascii_n!r} got {'ERR' if not ok else got!r} src={source!r}"
                    )
                else:
                    passed += 1

            # toAsciiT
            ok, got = lc.call("T", source)
            if ascii_t_err:
                if ok:
                    failed += 1
                    failures.append(f"L{lineno} T expect ERR got {got!r} src={source!r}")
                else:
                    passed += 1
            else:
                if not ok or got != to_ascii_t:
                    failed += 1
                    failures.append(
                        f"L{lineno} T want {to_ascii_t!r} got {'ERR' if not ok else got!r} src={source!r}"
                    )
                else:
                    passed += 1

            if failed >= 40:
                break
    finally:
        lc.close()

    print(f"idnatest_v2 passed={passed} failed={failed} skipped={skipped}")
    for f in failures[:40]:
        print(f"  FAIL {f}", file=sys.stderr)
    if failed:
        print("idna_uts46_FAIL", file=sys.stderr)
        return 1
    print("idna_uts46_ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

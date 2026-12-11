#!/usr/bin/env python3
"""Block commits that introduce credentials.

Scans only the lines added by the staged diff. Exits 1 on any finding.

Design note: this deliberately requires a credential-shaped *name* plus a
value of at least 20 characters, or a well-known provider token prefix. That
avoids the classic false positives (``maxTokens: 8192``, ``forbidden_secrets``
flags) which train people to bypass the hook.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

MAX_FILE_BYTES = 2_000_000

PROVIDER_PATTERNS = (
    ("openai/anthropic-style key", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,})")),
    ("github token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{20,})")),
    ("slack token", re.compile(r"\b(xox[baprs]-[A-Za-z0-9-]{10,})")),
    ("google api key", re.compile(r"\b(AIza[A-Za-z0-9_-]{20,})")),
    ("aws access key", re.compile(r"\b(AKIA[A-Z0-9]{16})")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
)

CREDENTIAL_ASSIGNMENT = re.compile(
    r"""
    ["']?
    [A-Za-z0-9_.-]*
    (?:api[_-]?key|apikey|access[_-]?key|secret[_-]?key|client[_-]?secret
       |auth[_-]?token|access[_-]?token|bearer[_-]?token|password|passwd|credential)
    [A-Za-z0-9_.-]*
    ["']?\s*[:=]\s*
    ["']?(?P<value>[^\s"',#]{20,})
    """,
    re.IGNORECASE | re.VERBOSE,
)

PLACEHOLDER = re.compile(
    r"""^(
        <.*>            # <REDACTED>
      | \$\{.*\}        # ${VAR}
      | \$[A-Z_]+       # $VAR
      | env:.*          # env:NAME
      | \{env:.*\}      # {env:NAME} (OpenCode)
      | \{file:.*\}     # {file:path} (OpenCode)
      | \{\{.*\}\}
      | changeme
      | placeholder
      | x{4,}
      | \*{3,}
      | -{3,}
    )$""",
    re.IGNORECASE | re.VERBOSE,
)

# Paths that are allowed to contain credential-shaped strings (fixtures, docs).
ALLOWLIST = tuple(
    item.strip()
    for item in os.getenv("SCAN_SECRETS_ALLOWLIST", "").split(",")
    if item.strip()
)


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        return ""
    return result.stdout


def staged_files() -> list[str]:
    out = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    return [path for path in out.split("\0") if path]


def added_lines(path: str):
    """Yield (line_number, text) for lines added in the staged version."""
    diff = git("diff", "--cached", "-U0", "--", path)
    current = None
    for raw in diff.splitlines():
        if raw.startswith("@@"):
            match = re.search(r"\+(\d+)", raw)
            current = int(match.group(1)) if match else None
            continue
        if raw.startswith("+++") or raw.startswith("---"):
            continue
        if raw.startswith("+") and current is not None:
            yield current, raw[1:]
            current += 1


def mask(value: str) -> str:
    if len(value) <= 6:
        return "*" * len(value)
    return f"{value[:3]}…{len(value)} chars"


def inspect(path: str) -> list[str]:
    findings = []
    for number, text in added_lines(path):
        for label, pattern in PROVIDER_PATTERNS:
            if pattern.search(text):
                findings.append(f"{path}:{number}: {label}")
                break
        else:
            match = CREDENTIAL_ASSIGNMENT.search(text)
            if match and not PLACEHOLDER.match(match.group("value")):
                findings.append(
                    f"{path}:{number}: credential assignment ({mask(match.group('value'))})"
                )
    return findings


def main() -> int:
    files = staged_files()
    if not files:
        return 0

    findings: list[str] = []
    for path in files:
        if any(path.startswith(prefix) for prefix in ALLOWLIST):
            continue
        if not os.path.isfile(path):
            continue
        try:
            if os.path.getsize(path) > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        findings.extend(inspect(path))

    if not findings:
        return 0

    print("scan_secrets: commit blocked — credential material staged\n", file=sys.stderr)
    for finding in findings:
        print(f"  {finding}", file=sys.stderr)
    print(
        "\nRemove the value, move it to an untracked env file, or add the path to "
        "SCAN_SECRETS_ALLOWLIST if it is a fixture.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

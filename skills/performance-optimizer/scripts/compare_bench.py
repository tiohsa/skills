#!/usr/bin/env python3
"""Local-only target safety checker and deterministic benchmark comparator.

Python 3.9+ standard library only.
Exit codes:
  0: Success / all targets verified as strictly local
  1: Input, parse, or CLI usage error
  2: Remote, unverified, socket, or missing target blocked (fail-closed)
"""

from __future__ import annotations

import argparse
import csv
import ipaddress
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, NoReturn
from urllib.parse import parse_qs, unquote, urlsplit

WATCHED_ENV_VARS = (
    "DATABASE_URL",
    "DB_URL",
    "REDIS_URL",
    "API_BASE_URL",
    "TARGET_URL",
)

HOST_QUERY_KEYS = frozenset({"host", "hostaddr"})
SOCKET_QUERY_KEYS = frozenset({"unix_socket", "socket", "sock"})
LOOPBACK_V4_NET = ipaddress.IPv4Network("127.0.0.0/8")
LOOPBACK_V6 = ipaddress.IPv6Address("::1")
SAFE_BARE_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
INVALID_TARGET_CHARS_RE = re.compile(r"[\s\\\x00-\x1f\x7f]")


class InputError(Exception):
    """Raised for invalid input files, formats, or benchmark samples."""


class StrictArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that exits with code 1 on usage errors.

    Reserves exit code 2 exclusively for fail-closed blocked targets.
    """

    def error(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        sys.stderr.write(f"{self.prog}: error: {message}\n")
        raise SystemExit(1)


def redact_target(raw: str) -> str:
    """Redact credentials, userinfo, and query parameter secrets from a target."""
    stripped = raw.strip()
    if not stripped:
        return "<EMPTY>"
    if stripped.lower() == ":memory:":
        return ":memory:"

    try:
        parsed = urlsplit(stripped)
    except ValueError:
        return "<REDACTED>"

    if not parsed.scheme:
        if SAFE_BARE_RE.fullmatch(stripped):
            return stripped
        return "<REDACTED>"

    scheme = parsed.scheme.lower()
    if scheme in ("sqlite", "sqlite3", "file") or scheme.startswith("sqlite+"):
        netloc = ""
        if parsed.netloc:
            if "@" in parsed.netloc:
                netloc = f"<REDACTED>@{parsed.netloc.rsplit('@', 1)[1]}"
            else:
                netloc = parsed.netloc
        path = parsed.path or ""
        query = "?<REDACTED>" if parsed.query else ""
        return f"{scheme}://{netloc}{path}{query}" if "//" in stripped else f"{scheme}:{path}{query}"

    netloc_parts: list[str] = []
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        netloc_parts.append("<REDACTED>@")
    if parsed.hostname:
        host = f"[{parsed.hostname}]" if ":" in parsed.hostname else parsed.hostname
        netloc_parts.append(host)
        try:
            port = parsed.port
        except ValueError:
            port = None
        if port is not None:
            netloc_parts.append(f":{port}")
    elif parsed.netloc:
        netloc_parts.append("<REDACTED>")

    query = "?<REDACTED>" if parsed.query else ""
    path = parsed.path or ""
    if parsed.netloc or "//" in stripped:
        return f"{scheme}://{''.join(netloc_parts)}{path}{query}"
    return f"{scheme}:{path}{query}"


def is_allowed_loopback_host(host: str) -> bool:
    """Return True strictly for localhost, *.localhost, 127.0.0.0/8, or ::1."""
    if not host:
        return False
    if INVALID_TARGET_CHARS_RE.search(host) or "%" in host or "/" in host:
        return False

    candidate = host.lower()
    if candidate.endswith("."):
        candidate = candidate[:-1]
    if not candidate:
        return False

    if candidate == "localhost" or candidate.endswith(".localhost"):
        return True

    try:
        addr = ipaddress.ip_address(candidate)
    except ValueError:
        return False

    if isinstance(addr, ipaddress.IPv4Address):
        return addr in LOOPBACK_V4_NET
    if isinstance(addr, ipaddress.IPv6Address):
        return addr == LOOPBACK_V6
    return False


def _validate_query_params(query: str, *, allow_host_override: bool) -> tuple[bool, str]:
    if not query:
        return True, ""

    params = parse_qs(query, keep_blank_values=True)
    for raw_key, values in params.items():
        key = raw_key.lower()
        if key in SOCKET_QUERY_KEYS:
            return False, f"unix socket parameter '{key}' is blocked"
        if key in HOST_QUERY_KEYS:
            if not allow_host_override:
                return False, f"host override parameter '{key}' is blocked"
            for val in values:
                for entry in val.split(","):
                    cleaned = entry.strip()
                    if not cleaned or cleaned.startswith("/") or not is_allowed_loopback_host(cleaned):
                        return False, f"non-loopback or socket '{key}' parameter blocked"
    return True, ""


def validate_target(raw: str) -> tuple[bool, str]:
    """Validate whether raw target string points strictly to an allowed local target."""
    if raw is None:
        return False, "missing target"

    stripped = raw.strip()
    if not stripped:
        return False, "empty target"

    if INVALID_TARGET_CHARS_RE.search(stripped):
        return False, "whitespace, backslash, or control character in target"

    if stripped.lower() == ":memory:":
        return True, "in-memory target"

    try:
        parsed = urlsplit(stripped)
    except ValueError:
        return False, "unparseable URL"

    scheme = parsed.scheme.lower()
    if not scheme:
        return False, "missing URL scheme or bare hostname blocked"

    if "unix" in scheme:
        return False, "unix socket scheme blocked"
    if scheme.endswith("+srv"):
        return False, "SRV discovery scheme blocked"

    # Reject ambiguous host:port strings parsed as scheme=host (e.g. localhost:5432).
    if not (scheme in ("sqlite", "sqlite3", "file") or scheme.startswith("sqlite+")) and not parsed.netloc and "://" not in stripped:
        return False, "missing '://' authority or bare host:port blocked"

    if scheme in ("sqlite", "sqlite3") or scheme.startswith("sqlite+"):
        if parsed.username is not None or parsed.password is not None:
            return False, "credentials in sqlite target blocked"
        if parsed.netloc:
            return False, "remote/non-empty authority in sqlite URL blocked"
        if "://" in parsed.path:
            return False, "nested URL in sqlite path blocked"
        ok, reason = _validate_query_params(parsed.query, allow_host_override=False)
        if not ok:
            return False, reason
        return True, "local sqlite target"

    if scheme == "file":
        if parsed.username is not None or parsed.password is not None:
            return False, "credentials in file URL blocked"
        if parsed.netloc:
            return False, "non-empty authority in file URL blocked"
        try:
            if parsed.port is not None:
                return False, "port in file URL blocked"
        except ValueError:
            return False, "invalid authority in file URL blocked"
        if not parsed.path:
            return False, "empty file path blocked"
        ok, reason = _validate_query_params(parsed.query, allow_host_override=False)
        if not ok:
            return False, reason
        return True, "local file target"

    decoded_netloc = unquote(parsed.netloc)
    # Strip optional userinfo before checking for unexpected slashes in host authority.
    host_segment = decoded_netloc.rsplit("@", 1)[-1]
    if "/" in host_segment:
        return False, "unix socket or slash in authority blocked"

    try:
        _ = parsed.port
    except ValueError:
        return False, "invalid port in URL"

    hostname = parsed.hostname
    if not hostname:
        return False, "missing hostname (possible unix socket target)"

    if not is_allowed_loopback_host(hostname):
        return False, "non-loopback or unverified host blocked"

    ok, reason = _validate_query_params(parsed.query, allow_host_override=True)
    if not ok:
        return False, reason

    return True, "local loopback target"


def cmd_check(args: argparse.Namespace) -> int:
    targets: list[tuple[str, str]] = []
    for url in args.target_url:
        targets.append(("--target-url", url))

    if args.check_env:
        for env_name in WATCHED_ENV_VARS:
            if env_name in os.environ:
                targets.append((env_name, os.environ[env_name]))

    if not targets:
        sys.stderr.write(
            "BLOCK: No target URL or watched environment variable supplied (fail-closed).\n"
        )
        return 2

    all_ok = True
    for source, raw_value in targets:
        safe_display = redact_target(raw_value)
        ok, reason = validate_target(raw_value)
        if ok:
            print(f"OK    {source}: {safe_display} ({reason})")
        else:
            all_ok = False
            print(f"BLOCK {source}: {safe_display} ({reason})")

    return 0 if all_ok else 2


def _parse_number(value: Any, context: str) -> float:
    if isinstance(value, bool):
        raise InputError(f"Boolean value is not a valid numeric sample ({context}).")
    if isinstance(value, (int, float)):
        num = float(value)
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            raise InputError(f"Empty numeric value ({context}).")
        try:
            num = float(text)
        except ValueError as exc:
            raise InputError(f"Non-numeric value {text!r} ({context}).") from exc
    else:
        raise InputError(f"Unsupported value type {type(value).__name__} ({context}).")

    if not math.isfinite(num):
        raise InputError(f"Non-finite numeric value {num!r} ({context}).")
    return num


def _load_json_samples(raw_text: str, field: str | None, path_label: str) -> list[float]:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise InputError(f"Invalid JSON in {path_label}: {exc}") from exc

    if isinstance(data, list):
        if not data:
            raise InputError(f"No samples found in {path_label}.")
        if all(isinstance(item, dict) for item in data):
            if not field:
                raise InputError(f"{path_label} contains objects; specify --field.")
            samples: list[float] = []
            for idx, item in enumerate(data):
                if field not in item:
                    raise InputError(f"Field {field!r} missing at index {idx} in {path_label}.")
                samples.append(_parse_number(item[field], f"{path_label}[{idx}].{field}"))
            return samples
        if field is not None:
            raise InputError(f"--field {field!r} cannot be used with a JSON list of scalars in {path_label}.")
        return [_parse_number(item, f"{path_label}[{idx}]") for idx, item in enumerate(data)]

    if isinstance(data, dict):
        if field:
            if field not in data:
                raise InputError(f"Field {field!r} not found in JSON object {path_label}.")
            series = data[field]
            if not isinstance(series, list):
                raise InputError(f"Field {field!r} in {path_label} must contain a list of numbers.")
            if not series:
                raise InputError(f"Field {field!r} in {path_label} is empty.")
            return [_parse_number(item, f"{path_label}.{field}[{idx}]") for idx, item in enumerate(series)]

        list_keys = [k for k, v in data.items() if isinstance(v, list)]
        if len(list_keys) == 1:
            key = list_keys[0]
            series = data[key]
            if not series:
                raise InputError(f"Field {key!r} in {path_label} is empty.")
            return [_parse_number(item, f"{path_label}.{key}[{idx}]") for idx, item in enumerate(series)]
        raise InputError(f"JSON object in {path_label} requires --field to select a numeric sample list.")

    raise InputError(f"Unsupported JSON root type in {path_label}; expected list or object.")


def _is_float_token(token: str) -> bool:
    try:
        float(token.strip())
        return True
    except ValueError:
        return False


def _load_csv_samples(raw_text: str, field: str | None, path_label: str) -> list[float]:
    rows = [
        row for row in csv.reader(raw_text.splitlines())
        if any(cell.strip() for cell in row)
    ]
    if not rows:
        raise InputError(f"No rows found in CSV {path_label}.")

    first = rows[0]
    has_header = any(not _is_float_token(cell) for cell in first if cell.strip()) or (
        field is not None and field in [cell.strip() for cell in first]
    )

    if has_header:
        headers = [cell.strip() for cell in first]
        data_rows = rows[1:]
        if not data_rows:
            raise InputError(f"CSV {path_label} has a header but no data rows.")
        if field:
            matches = [i for i, name in enumerate(headers) if name == field]
            if len(matches) != 1:
                raise InputError(f"Field {field!r} not uniquely found in CSV header of {path_label}.")
            col_idx = matches[0]
        elif len(headers) == 1:
            col_idx = 0
        else:
            raise InputError(f"CSV {path_label} has multiple columns; specify --field.")
    else:
        if field is not None:
            raise InputError(f"CSV {path_label} has no header; cannot select --field {field!r}.")
        data_rows = rows
        if any(len(row) != 1 for row in data_rows):
            raise InputError(f"Headerless CSV {path_label} must contain exactly one numeric column.")
        col_idx = 0

    samples: list[float] = []
    for row_num, row in enumerate(data_rows, start=2 if has_header else 1):
        if col_idx >= len(row):
            raise InputError(f"Row {row_num} missing column {col_idx} in {path_label}.")
        samples.append(_parse_number(row[col_idx], f"{path_label}:row {row_num}"))
    return samples


def _load_text_samples(raw_text: str, field: str | None, path_label: str) -> list[float]:
    if field is not None:
        raise InputError(f"--field {field!r} cannot be used with newline numeric text {path_label}.")
    samples: list[float] = []
    for line_num, line in enumerate(raw_text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        samples.append(_parse_number(stripped, f"{path_label}:line {line_num}"))
    if not samples:
        raise InputError(f"No numeric samples found in {path_label}.")
    return samples


def load_samples(path_str: str, field: str | None) -> list[float]:
    path = Path(path_str)
    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"Failed to read {path_str}: {exc}") from exc

    if not raw_text.strip():
        raise InputError(f"Input file {path_str} is empty.")

    suffix = path.suffix.lower()
    stripped = raw_text.lstrip()
    if suffix == ".json" or stripped.startswith(("[", "{")):
        samples = _load_json_samples(raw_text, field, path_str)
    elif suffix == ".csv" or (
        "," in raw_text and not all(_is_float_token(line) for line in raw_text.splitlines() if line.strip() and not line.strip().startswith("#"))
    ):
        samples = _load_csv_samples(raw_text, field, path_str)
    else:
        samples = _load_text_samples(raw_text, field, path_str)

    if len(samples) < 1:
        raise InputError(f"At least 1 finite numeric sample is required in {path_str}.")
    return samples


def percentile(sorted_values: list[float], pct: float) -> float:
    """Compute percentile via linear interpolation over sorted_values."""
    if len(sorted_values) == 1:
        return sorted_values[0]
    pos = (len(sorted_values) - 1) * pct
    low = math.floor(pos)
    high = math.ceil(pos)
    if low == high:
        return sorted_values[low]
    weight = pos - low
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * weight


def summarize(samples: list[float]) -> dict[str, float | int]:
    ordered = sorted(samples)
    return {
        "count": len(ordered),
        "p50": percentile(ordered, 0.50),
        "p95": percentile(ordered, 0.95),
        "mean": sum(ordered) / len(ordered),
        "min": ordered[0],
        "max": ordered[-1],
    }


def improvement_rate(before: float, after: float, higher_is_better: bool) -> float | None:
    if before <= 0:
        return None
    if higher_is_better:
        return ((after - before) / before) * 100.0
    return ((before - after) / before) * 100.0


def fmt_num(value: float, unit: str) -> str:
    return f"{value:.3f} {unit}".strip()


def fmt_pct(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:+.2f}%"


def cmd_compare(args: argparse.Namespace) -> int:
    try:
        before_samples = load_samples(args.before, args.field)
        after_samples = load_samples(args.after, args.field)
    except InputError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 1

    before_stats = summarize(before_samples)
    after_stats = summarize(after_samples)
    higher = bool(args.higher_is_better)

    imp = {
        "p50": improvement_rate(float(before_stats["p50"]), float(after_stats["p50"]), higher),
        "p95": improvement_rate(float(before_stats["p95"]), float(after_stats["p95"]), higher),
        "mean": improvement_rate(float(before_stats["mean"]), float(after_stats["mean"]), higher),
    }

    if higher:
        regression = (
            float(after_stats["p50"]) < float(before_stats["p50"])
            or float(after_stats["p95"]) < float(before_stats["p95"])
        )
        direction = "higher_is_better"
    else:
        regression = (
            float(after_stats["p50"]) > float(before_stats["p50"])
            or float(after_stats["p95"]) > float(before_stats["p95"])
        )
        direction = "lower_is_better"

    if args.format == "json":
        payload = {
            "unit": args.unit,
            "direction": direction,
            "before": before_stats,
            "after": after_stats,
            "improvement_pct": imp,
            "regression": regression,
        }
        print(json.dumps(payload, indent=2))
        return 0

    lines = [
        "| Metric | Before | After | Improvement |",
        "| :--- | ---: | ---: | ---: |",
        f"| Samples | {before_stats['count']} | {after_stats['count']} | - |",
        f"| P50 | {fmt_num(float(before_stats['p50']), args.unit)} | {fmt_num(float(after_stats['p50']), args.unit)} | {fmt_pct(imp['p50'])} |",
        f"| P95 | {fmt_num(float(before_stats['p95']), args.unit)} | {fmt_num(float(after_stats['p95']), args.unit)} | {fmt_pct(imp['p95'])} |",
        f"| Mean | {fmt_num(float(before_stats['mean']), args.unit)} | {fmt_num(float(after_stats['mean']), args.unit)} | {fmt_pct(imp['mean'])} |",
        f"| Min | {fmt_num(float(before_stats['min']), args.unit)} | {fmt_num(float(after_stats['min']), args.unit)} | - |",
        f"| Max | {fmt_num(float(before_stats['max']), args.unit)} | {fmt_num(float(after_stats['max']), args.unit)} | - |",
        "",
        f"- **Direction**: {direction.replace('_', ' ')}",
        f"- **Regression**: {'Yes' if regression else 'No'}",
    ]
    print("\n".join(lines))
    return 0


def build_parser() -> StrictArgumentParser:
    parser = StrictArgumentParser(
        prog="compare_bench.py",
        description=(
            "Local-only target safety checker and deterministic Before/After "
            "benchmark comparator (Python 3.9+ stdlib only)."
        ),
        epilog=(
            "Exit codes: 0 = ok/safe, 1 = input/usage error, "
            "2 = remote, unverified, socket, or missing target blocked."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser(
        "check",
        help="Verify target URLs/env vars point strictly to allowed local targets (fail-closed).",
        description=(
            "Strictly allows localhost, *.localhost, 127.0.0.0/8, ::1, :memory:, "
            "local sqlite:/sqlite3:/sqlite+...:, and local file: targets. Blocks remote hosts, "
            "bare container names, non-loopback IPs, Unix sockets, and missing targets (exit 2). "
            "Credentials and query parameters are redacted as <REDACTED>."
        ),
    )
    check_parser.add_argument(
        "--target-url",
        action="append",
        default=[],
        help="Target URL to validate (repeatable). Explicit URL scheme required except :memory:.",
    )
    check_parser.add_argument(
        "--check-env",
        action="store_true",
        help=f"Validate set environment variables: {', '.join(WATCHED_ENV_VARS)}.",
    )
    check_parser.set_defaults(func=cmd_check)

    compare_parser = subparsers.add_parser(
        "compare",
        help="Compare Before and After benchmark files (JSON, CSV, or newline numeric text).",
        description=(
            "Computes sample count, P50, P95, mean, min, max, improvement rate "
            "(N/A when before <= 0), and regression flag."
        ),
    )
    compare_parser.add_argument("before", help="Path to baseline benchmark file.")
    compare_parser.add_argument("after", help="Path to post-change benchmark file.")
    compare_parser.add_argument(
        "--field",
        default=None,
        help="Object key (JSON) or column name (CSV) containing numeric samples.",
    )
    compare_parser.add_argument(
        "--unit",
        default="ms",
        help="Unit label for Markdown/JSON output (default: ms).",
    )
    compare_parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    compare_parser.add_argument(
        "--higher-is-better",
        action="store_true",
        help="Treat higher values as better (e.g., throughput req/s). Default is lower-is-better latency.",
    )
    compare_parser.set_defaults(func=cmd_compare)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())

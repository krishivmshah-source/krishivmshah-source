"""Updates assets/projects.svg and README.md with live repository activity."""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

HANDLE = "krishivmshah-source"

PROJECTS = [
    (
        "aegis-ops",
        "Rust, Python",
        "2.67 ms E2E, +17.1 dB AWQ",
        "Closed-loop incident triage combining an integer-tick order book monitor, BuildKit log scrubber, BM25+/HNSW search, 4-bit Q4_AWQ scoring, sharded MVCC state, and XOR-peeled DNS TXT broadcast.",
    ),
    (
        "baremetal-int4",
        "Rust",
        "6.36x, 2.87 GFLOP/s CPU",
        "Group-32 activation-aware 4-bit GEMV kernels (Q4_AWQ) and a minimal Vision-Language Transformer forward pass with no external crates.",
    ),
    (
        "build-your-own-hybrid-rag",
        "Rust, Python",
        "96.2% Recall@10, 4,970 QPS",
        "From-scratch hybrid search engine: syntactic line chunker, LEB128 varint BM25+ with MaxScore skipping, multi-layer HNSW graph, and RRF.",
    ),
    (
        "refdrop",
        "Rust",
        "99.95% @ 10% UDP loss",
        "Encrypted config transfer across isolated nodes over rotating Git refs and 2D XOR erasure-coded RFC 1035 DNS TXT packets.",
    ),
    (
        "gistdb",
        "Python",
        "0-quota HTTP 304 reads",
        "16-shard versioned key-value store backed by GitHub Gists, conditional ETag caching, HLC LWW merge, and client-side Encrypt-then-MAC.",
    ),
    (
        "dockopsy",
        "Python",
        "< 5 ms offline parse",
        "CLI diagnostic tool that parses multi-stage Dockerfile graphs, scrubs high-entropy secrets from BuildKit logs, and emits unified diff fixes.",
    ),
    (
        "awesome-uk-fintech-oss",
        "Rust, TOML",
        "10.26M ord/s (97.5 ns)",
        "Directory of UK Open Banking and London low-latency trading libraries, paired with a fixed-point Rust limit order book benchmark.",
    ),
    (
        "awesome-local-first-ai",
        "Python, TOML",
        "20 CI-checked projects",
        "TOML-backed directory of local inference kernels, embedded vector indexes, WebGPU runtimes, and CRDT state engines.",
    ),
]


def fetch_repo_dates(token: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{HANDLE}-status-updater",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        f"https://api.github.com/users/{HANDLE}/repos?per_page=100&sort=updated",
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            items = json.loads(resp.read().decode("utf-8"))
            return {r["name"]: (r.get("pushed_at") or "")[:10] for r in items}
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
        return {}


def build_projects_svg(pushed_dates: dict[str, str], synced_date: str) -> str:
    row_h = 30
    top_h = 68
    total_h = top_h + len(PROJECTS) * row_h + 16

    rows = []
    for i, (name, lang, bench, _) in enumerate(PROJECTS):
        y = top_h + i * row_h
        pushed = pushed_dates.get(name, synced_date)
        rows.append(
            f'  <line x1="18" y1="{y - 6}" x2="782" y2="{y - 6}" stroke="#21262d" stroke-width="1"/>\n'
            f'  <text x="20" y="{y + 12}" fill="#58a6ff" font-family="monospace" font-size="12">{html.escape(name)}</text>\n'
            f'  <text x="260" y="{y + 12}" fill="#8b949e" font-family="monospace" font-size="12">{html.escape(lang)}</text>\n'
            f'  <text x="405" y="{y + 12}" fill="#c9d1d9" font-family="monospace" font-size="12">{html.escape(bench)}</text>\n'
            f'  <text x="685" y="{y + 12}" fill="#8b949e" font-family="monospace" font-size="12">{html.escape(pushed)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{total_h}" viewBox="0 0 800 {total_h}">
  <rect width="800" height="{total_h}" rx="6" fill="#0d1117" stroke="#30363d" stroke-width="1"/>
  <text x="20" y="28" fill="#e6edf3" font-family="monospace" font-size="13" font-weight="bold">{HANDLE} / repositories</text>
  <text x="650" y="28" fill="#8b949e" font-family="monospace" font-size="11">updated {synced_date}</text>
  <text x="20" y="52" fill="#8b949e" font-family="monospace" font-size="11">REPO</text>
  <text x="260" y="52" fill="#8b949e" font-family="monospace" font-size="11">STACK</text>
  <text x="405" y="52" fill="#8b949e" font-family="monospace" font-size="11">BENCHMARK / INVARIANT</text>
  <text x="685" y="52" fill="#8b949e" font-family="monospace" font-size="11">LAST PUSH</text>
{chr(10).join(rows)}
</svg>
"""


def build_readme() -> str:
    lines = [
        "### Krishiv Shah",
        "",
        "Systems and infrastructure software in Rust and Python. Mostly interested in storage internals, quantized local inference, network protocols, and low-latency execution engines.",
        "",
        "![Repositories](assets/projects.svg)",
        "",
        "#### Projects",
        "",
    ]
    for name, lang, _, summary in PROJECTS:
        lines.append(f"- **[{name}](https://github.com/{HANDLE}/{name})** (`{lang}`) - {summary}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    dates = fetch_repo_dates(os.environ.get("GITHUB_TOKEN"))

    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "projects.svg").write_text(build_projects_svg(dates, today), encoding="utf-8")
    (root / "README.md").write_text(build_readme(), encoding="utf-8")
    print(f"updated README.md and assets/projects.svg ({today})")


if __name__ == "__main__":
    main()

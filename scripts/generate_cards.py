#!/usr/bin/env python3
"""Generate self-contained GitHub profile SVG cards (light & dark themes).

Uses only the Python standard library. Fetches public repository statistics
from the GitHub GraphQL API via GITHUB_TOKEN (for CI) or the local `gh` CLI.
"""

from __future__ import annotations

import html
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("PROFILE_USERNAME", "f62t6gz9mr")
DISPLAY_NAME = os.environ.get("PROFILE_DISPLAY_NAME", "f62t6gz9mr")
ROLE_LINE = os.environ.get("PROFILE_ROLE", "AI Infra · Agent Engineering · Full-Stack")
SUB_LINE = os.environ.get(
    "PROFILE_TAGLINE", "CUDA & LLM gateways · MCP/AX agents · 3D sim & security"
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers {
      totalCount
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
      }
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
    }
    repositories(
      first: 100
      privacy: PUBLIC
      isFork: false
      ownerAffiliations: OWNER
      orderBy: {field: UPDATED_AT, direction: DESC}
    ) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
"""

LANG_COLOR_OVERRIDE = {
    "Cuda": "#76b900",
    "CUDA": "#76b900",
    "TypeScript": "#3178c6",
    "Python": "#3572A5",
    "CSS": "#7c5cbf",
    "JavaScript": "#eab308",
    "Shell": "#4ea832",
    "PowerShell": "#0168b5",
    "AutoHotkey": "#6594b9",
}

THEMES = {
    "light": {
        "hero_bg_1": "#eef6ff",
        "hero_bg_2": "#dcecff",
        "hero_bg_3": "#e8f3ff",
        "hero_border": "#cfe0f5",
        "hero_glow": "#93c5fd",
        "hero_dot": "#93c5fd",
        "hero_dot_opacity": "0.28",
        "prompt": "#5f7a9d",
        "title": "#0f172a",
        "accent": "#1d4ed8",
        "role": "#334155",
        "sub": "#5b708b",
        "win_bg": "#ffffff",
        "win_bar": "#f4f7fb",
        "win_border": "#dbe5f1",
        "win_title": "#64748b",
        "win_shadow": "#1e3a8a",
        "win_shadow_op": "0.10",
        "code_kw": "#cf222e",
        "code_fn": "#1d4ed8",
        "code_type": "#0e7490",
        "code_str": "#0a7a4b",
        "code_num": "#b45309",
        "code_txt": "#1e293b",
        "code_pun": "#64748b",
        "code_cmt": "#8b9bb0",
        "card_bg_1": "#f7fbff",
        "card_bg_2": "#eef5ff",
        "card_border": "#d0e1f4",
        "card_title": "#1d4ed8",
        "card_label": "#334155",
        "card_value": "#0f172a",
        "card_muted": "#64748b",
        "icon_color": "#2563eb",
        "ring_track": "#d8e6f7",
        "ring_arc": "#1d4ed8",
        "bar_bg": "#dce7f4",
        "divider": "#dce7f4",
    },
    "dark": {
        "hero_bg_1": "#0d1526",
        "hero_bg_2": "#111f38",
        "hero_bg_3": "#0e1a30",
        "hero_border": "#243754",
        "hero_glow": "#2563eb",
        "hero_dot": "#3b82f6",
        "hero_dot_opacity": "0.16",
        "prompt": "#7aa2d4",
        "title": "#f1f5f9",
        "accent": "#60a5fa",
        "role": "#cbd5e1",
        "sub": "#8aa0be",
        "win_bg": "#0a101d",
        "win_bar": "#111a2d",
        "win_border": "#263650",
        "win_title": "#8aa0be",
        "win_shadow": "#000000",
        "win_shadow_op": "0.45",
        "code_kw": "#ff7b72",
        "code_fn": "#79c0ff",
        "code_type": "#56d4dd",
        "code_str": "#7ee787",
        "code_num": "#f2cc60",
        "code_txt": "#e2e8f0",
        "code_pun": "#8b9cb5",
        "code_cmt": "#62738c",
        "card_bg_1": "#0f172a",
        "card_bg_2": "#111c33",
        "card_border": "#243754",
        "card_title": "#60a5fa",
        "card_label": "#cbd5e1",
        "card_value": "#f8fafc",
        "card_muted": "#8aa0be",
        "icon_color": "#60a5fa",
        "ring_track": "#1e2e49",
        "ring_arc": "#60a5fa",
        "bar_bg": "#1e2e49",
        "divider": "#1e2e49",
    },
}


def fetch_github_stats(login: str) -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    payload = json.dumps(
        {"query": GRAPHQL_QUERY, "variables": {"login": login}}
    ).encode("utf-8")

    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{login}-profile-readme",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    else:
        proc = subprocess.run(
            [
                "gh",
                "api",
                "graphql",
                "-f",
                f"query={GRAPHQL_QUERY}",
                "-f",
                f"login={login}",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        raw = json.loads(proc.stdout)

    if "errors" in raw:
        raise RuntimeError(f"GraphQL errors: {raw['errors']}")

    user = raw["data"]["user"]
    repos = user["repositories"]["nodes"]
    cc = user["contributionsCollection"]

    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks = sum(r["forkCount"] for r in repos)
    lang_bytes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}

    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            if name == "Cuda":
                name = "CUDA"
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
            lang_colors[name] = LANG_COLOR_OVERRIDE.get(
                name, edge["node"].get("color") or "#64748b"
            )

    total_bytes = sum(lang_bytes.values())
    sorted_langs = [
        {
            "name": k,
            "bytes": v,
            "pct": (v / total_bytes * 100.0) if total_bytes else 0.0,
            "color": lang_colors[k],
        }
        for k, v in sorted(lang_bytes.items(), key=lambda item: -item[1])
    ]

    return {
        "login": login,
        "public_repos": user["repositories"]["totalCount"],
        "stars": total_stars,
        "forks": total_forks,
        "followers": user["followers"]["totalCount"],
        "contributions_1y": cc["contributionCalendar"]["totalContributions"],
        "commits_1y": cc["totalCommitContributions"],
        "prs_1y": cc["totalPullRequestContributions"],
        "issues_1y": cc["totalIssueContributions"],
        "total_bytes": total_bytes,
        "languages": sorted_langs,
    }


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def fmt_bytes_short(num_bytes: int) -> str:
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_048_576:.1f} MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_024:.0f} KB"
    return f"{num_bytes} B"


def fmt_num(n: int) -> str:
    if n >= 10_000:
        return f"{n / 1_000:.1f}k"
    return f"{n:,}"


def render_hero(theme_name: str) -> str:
    t = THEMES[theme_name]
    name_size = 44 if len(DISPLAY_NAME) <= 10 else 38
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" role="img" aria-label="Hi there, I'm {esc(DISPLAY_NAME)} — {esc(ROLE_LINE)}">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['hero_bg_1']}"/>
      <stop offset="52%" stop-color="{t['hero_bg_2']}"/>
      <stop offset="100%" stop-color="{t['hero_bg_3']}"/>
    </linearGradient>
    <radialGradient id="glow-{theme_name}" cx="78%" cy="32%" r="48%">
      <stop offset="0%" stop-color="{t['hero_glow']}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t['hero_glow']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow2-{theme_name}" cx="15%" cy="88%" r="42%">
      <stop offset="0%" stop-color="{t['hero_glow']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['hero_glow']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots-{theme_name}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="{t['hero_dot']}" fill-opacity="{t['hero_dot_opacity']}"/>
    </pattern>
    <filter id="shadow-{theme_name}" x="-12%" y="-12%" width="124%" height="132%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="{t['win_shadow']}" flood-opacity="{t['win_shadow_op']}"/>
    </filter>
    <clipPath id="clip-{theme_name}">
      <rect x="0" y="0" width="900" height="300" rx="20"/>
    </clipPath>
    <clipPath id="win-clip-{theme_name}">
      <rect x="444" y="42" width="414" height="216" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip-{theme_name})">
    <rect width="900" height="300" fill="url(#bg-{theme_name})"/>
    <rect width="900" height="300" fill="url(#dots-{theme_name})"/>
    <rect width="900" height="300" fill="url(#glow-{theme_name})"/>
    <rect width="900" height="300" fill="url(#glow2-{theme_name})"/>

    <!-- Subtle top-right geometric ring -->
    <circle cx="848" cy="26" r="120" fill="none" stroke="{t['hero_dot']}" stroke-opacity="0.12" stroke-width="1.5"/>
    <circle cx="848" cy="26" r="165" fill="none" stroke="{t['hero_dot']}" stroke-opacity="0.07" stroke-width="1"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="298.5" rx="19.25" fill="none" stroke="{t['hero_border']}" stroke-width="1.5"/>

  <!-- Left intro column -->
  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
    <text x="52" y="72" font-family="'SFMono-Regular', ui-monospace, 'Cascadia Code', Consolas, Menlo, monospace" font-size="15" font-weight="600" fill="{t['prompt']}">$ whoami</text>

    <text x="52" y="128" font-size="{name_size}" font-weight="800" fill="{t['title']}" letter-spacing="-0.8">Hi there,</text>
    <text x="52" y="178" font-size="{name_size}" font-weight="800" letter-spacing="-0.8">
      <tspan fill="{t['title']}">I&apos;m </tspan><tspan fill="{t['accent']}">{esc(DISPLAY_NAME)}</tspan>
    </text>

    <text x="52" y="220" font-size="19" font-weight="600" fill="{t['role']}">{esc(ROLE_LINE)}</text>
    <text x="52" y="248" font-family="'SFMono-Regular', ui-monospace, 'Cascadia Code', Consolas, Menlo, monospace" font-size="12.5" fill="{t['sub']}">{esc(SUB_LINE)}</text>
  </g>

  <!-- Right macOS-style code card -->
  <g filter="url(#shadow-{theme_name})">
    <rect x="444" y="42" width="414" height="216" rx="14" fill="{t['win_bg']}"/>
  </g>
  <g clip-path="url(#win-clip-{theme_name})">
    <rect x="444" y="42" width="414" height="34" fill="{t['win_bar']}"/>
    <line x1="444" y1="76" x2="858" y2="76" stroke="{t['win_border']}" stroke-width="1"/>
  </g>
  <rect x="444.5" y="42.5" width="413" height="215" rx="13.5" fill="none" stroke="{t['win_border']}" stroke-width="1"/>

  <!-- Traffic light dots -->
  <circle cx="464" cy="59" r="5" fill="#ff5f56"/>
  <circle cx="481" cy="59" r="5" fill="#ffbd2e"/>
  <circle cx="498" cy="59" r="5" fill="#27c93f"/>
  <text x="651" y="63.5" text-anchor="middle" font-family="'SFMono-Regular', ui-monospace, 'Cascadia Code', Consolas, Menlo, monospace" font-size="12" font-weight="600" fill="{t['win_title']}">muse_tp2.cu</text>

  <!-- Code snippet (from public repo muse-tp2) -->
  <g font-family="'SFMono-Regular', ui-monospace, 'Cascadia Code', Consolas, Menlo, monospace" font-size="12.4" fill="{t['code_txt']}">
    <text x="464" y="103"><tspan fill="{t['code_kw']}">auto</tspan> engine <tspan fill="{t['code_pun']}">=</tspan> <tspan fill="{t['code_type']}">MuseTP2</tspan><tspan fill="{t['code_pun']}">::</tspan><tspan fill="{t['code_fn']}">init</tspan><tspan fill="{t['code_pun']}">()</tspan></text>
    <text x="464" y="123">  <tspan fill="{t['code_pun']}">.</tspan><tspan fill="{t['code_fn']}">gpus</tspan><tspan fill="{t['code_pun']}">(</tspan><tspan fill="{t['code_num']}">2</tspan><tspan fill="{t['code_pun']}">,</tspan> <tspan fill="{t['code_str']}">&quot;RTX 2080 Ti 22G&quot;</tspan><tspan fill="{t['code_pun']}">)</tspan></text>
    <text x="464" y="143">  <tspan fill="{t['code_pun']}">.</tspan><tspan fill="{t['code_fn']}">nvlink</tspan><tspan fill="{t['code_pun']}">(</tspan><tspan fill="{t['code_type']}">ZeroNCCL</tspan><tspan fill="{t['code_pun']}">::</tspan>ReleaseAcquire<tspan fill="{t['code_pun']}">)</tspan></text>
    <text x="464" y="163">  <tspan fill="{t['code_pun']}">.</tspan><tspan fill="{t['code_fn']}">attn</tspan><tspan fill="{t['code_pun']}">(</tspan><tspan fill="{t['code_type']}">SM75</tspan><tspan fill="{t['code_pun']}">::</tspan>FlashAttn_MMA<tspan fill="{t['code_pun']}">)</tspan></text>
    <text x="464" y="183">  <tspan fill="{t['code_pun']}">.</tspan><tspan fill="{t['code_fn']}">ctx</tspan><tspan fill="{t['code_pun']}">(</tspan><tspan fill="{t['code_num']}">262144</tspan><tspan fill="{t['code_pun']}">).</tspan><tspan fill="{t['code_fn']}">draft</tspan><tspan fill="{t['code_pun']}">(</tspan><tspan fill="{t['code_str']}">&quot;DFlash2&quot;</tspan><tspan fill="{t['code_pun']}">);</tspan></text>
    <text x="464" y="213">engine<tspan fill="{t['code_pun']}">.</tspan><tspan fill="{t['code_fn']}">serve</tspan><tspan fill="{t['code_pun']}">(</tspan><tspan fill="{t['code_str']}">&quot;openai://:8000&quot;</tspan><tspan fill="{t['code_pun']}">);</tspan></text>
    <text x="464" y="236" fill="{t['code_cmt']}">// 26.0 GB/s KV DMA · ~10s warm load</text>
  </g>
</svg>
"""


def render_stats(stats: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    rows = [
        ("Public Repositories", fmt_num(stats["public_repos"]), "repo"),
        ("Total Stars Earned", fmt_num(stats["stars"]), "star"),
        ("Contributions (1Y)", fmt_num(stats["contributions_1y"]), "pulse"),
        ("Public Commits (1Y)", fmt_num(stats["commits_1y"]), "commit"),
        ("PRs / Issues (1Y)", f"{stats['prs_1y']} / {stats['issues_1y']}", "pr"),
    ]

    def icon_svg(kind: str, y: int) -> str:
        c = t["icon_color"]
        if kind == "star":
            return f'<path d="M8 1.6l1.9 3.9 4.3.6-3.1 3 .7 4.3L8 11.4l-3.8 2 .7-4.3-3.1-3 4.3-.6L8 1.6z" transform="translate(24,{y - 12})" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>'
        if kind == "commit":
            return f'<g transform="translate(24,{y - 12})" fill="none" stroke="{c}" stroke-width="1.4"><circle cx="8" cy="8" r="2.8"/><line x1="1.5" y1="8" x2="5.2" y2="8"/><line x1="10.8" y1="8" x2="14.5" y2="8"/></g>'
        if kind == "pr":
            return f'<g transform="translate(24,{y - 12})" fill="none" stroke="{c}" stroke-width="1.4"><circle cx="4.5" cy="3.8" r="1.9"/><circle cx="4.5" cy="12.2" r="1.9"/><circle cx="11.5" cy="12.2" r="1.9"/><line x1="4.5" y1="5.7" x2="4.5" y2="10.3"/><path d="M11.5 10.3V6a2 2 0 0 0-2-2H8"/></g>'
        if kind == "pulse":
            return f'<path d="M1.5 8h3l1.8-4.5 2.6 9 2-4.5h3.6" transform="translate(24,{y - 12})" fill="none" stroke="{c}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        return f'<g transform="translate(24,{y - 12})" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"><rect x="2.5" y="2" width="11" height="12" rx="1.8"/><line x1="2.5" y1="10.5" x2="13.5" y2="10.5"/></g>'

    row_parts = []
    start_y = 66
    step_y = 25
    for idx, (label, value, kind) in enumerate(rows):
        y = start_y + idx * step_y
        row_parts.append(icon_svg(kind, y))
        row_parts.append(
            f'<text x="48" y="{y}" font-size="13" font-weight="500" fill="{t["card_label"]}">{esc(label)}</text>'
        )
        row_parts.append(
            f'<text x="272" y="{y}" text-anchor="end" font-size="13" font-weight="700" fill="{t["card_value"]}">{esc(value)}</text>'
        )

    code_size_label = fmt_bytes_short(stats["total_bytes"])
    # Ring shows visual fill proportional to languages/repos richness (capped cleanly)
    r = 45
    circ = 2 * 3.14159265 * r
    frac = min(max(stats["total_bytes"] / 1_600_000, 0.25), 0.92)
    dash = circ * frac

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="196" viewBox="0 0 440 196" role="img" aria-label="{esc(stats['login'])} GitHub Stats">
  <defs>
    <linearGradient id="sbg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_bg_1']}"/>
      <stop offset="100%" stop-color="{t['card_bg_2']}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="438.5" height="194.5" rx="12" fill="url(#sbg-{theme_name})" stroke="{t['card_border']}" stroke-width="1.5"/>

  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
    <text x="24" y="34" font-size="15.5" font-weight="700" fill="{t['card_title']}">{esc(stats['login'])}&apos;s GitHub Stats</text>
    <line x1="24" y1="45" x2="416" y2="45" stroke="{t['divider']}" stroke-width="1"/>
    {"".join(row_parts)}

    <!-- Circular public code gauge -->
    <g transform="translate(362, 118)">
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="{t['ring_track']}" stroke-width="6"/>
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="{t['ring_arc']}" stroke-width="6" stroke-linecap="round"
        stroke-dasharray="{dash:.2f} {circ:.2f}" transform="rotate(-90)"/>
      <text x="0" y="2" text-anchor="middle" font-size="15.5" font-weight="800" fill="{t['card_value']}">{esc(code_size_label)}</text>
      <text x="0" y="17" text-anchor="middle" font-size="7.5" font-weight="700" letter-spacing="0.45" fill="{t['card_muted']}">PUBLIC CODE</text>
    </g>
  </g>
</svg>
"""


def render_langs(stats: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    langs = stats["languages"]
    top = langs[:6]
    other_pct = sum(l["pct"] for l in langs[6:])
    if other_pct >= 0.05:
        bar_items = top + [
            {"name": "Other", "pct": other_pct, "color": "#94a3b8"}
        ]
    else:
        bar_items = top

    bar_x = 24
    bar_w = 392
    bar_y = 60
    bar_h = 11

    segs = []
    cur_x = float(bar_x)
    for i, item in enumerate(bar_items):
        w = bar_w * (item["pct"] / 100.0)
        if i == len(bar_items) - 1:
            w = max(bar_x + bar_w - cur_x, 0.0)
        if w > 0:
            segs.append(
                f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{w:.2f}" height="{bar_h}" fill="{item["color"]}"/>'
            )
            cur_x += w

    legend_parts = []
    col_x = [24, 236]
    row_start = 100
    row_step = 26
    display_langs = bar_items[:6]
    for idx, item in enumerate(display_langs):
        col = idx // 3
        row = idx % 3
        x = col_x[col]
        y = row_start + row * row_step
        pct_str = f"{item['pct']:.2f}%"
        legend_parts.append(
            f'<circle cx="{x + 5}" cy="{y - 4.5}" r="4.8" fill="{item["color"]}"/>'
            f'<text x="{x + 17}" y="{y}" font-size="12.5" font-weight="600" fill="{t["card_label"]}">{esc(item["name"])}</text>'
            f'<text x="{x + 180}" y="{y}" text-anchor="end" font-family="\'SFMono-Regular\', ui-monospace, Consolas, Menlo, monospace" font-size="12" fill="{t["card_muted"]}">{pct_str}</text>'
        )

    note = "Public non-fork repositories · via GitHub GraphQL API"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="196" viewBox="0 0 440 196" role="img" aria-label="Most used languages">
  <defs>
    <linearGradient id="lbg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_bg_1']}"/>
      <stop offset="100%" stop-color="{t['card_bg_2']}"/>
    </linearGradient>
    <clipPath id="bar-clip-{theme_name}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5.5"/>
    </clipPath>
  </defs>
  <rect x="0.75" y="0.75" width="438.5" height="194.5" rx="12" fill="url(#lbg-{theme_name})" stroke="{t['card_border']}" stroke-width="1.5"/>

  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
    <text x="24" y="34" font-size="15.5" font-weight="700" fill="{t['card_title']}">Most used languages</text>
    <line x1="24" y1="45" x2="416" y2="45" stroke="{t['divider']}" stroke-width="1"/>

    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5.5" fill="{t['bar_bg']}"/>
    <g clip-path="url(#bar-clip-{theme_name})">
      {"".join(segs)}
    </g>

    {"".join(legend_parts)}
    <text x="24" y="177" font-size="10.5" fill="{t['card_muted']}">{esc(note)}</text>
  </g>
</svg>
"""


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    stats = fetch_github_stats(USERNAME)

    for theme in ("light", "dark"):
        suffix = "" if theme == "light" else "-dark"
        (ASSETS / f"hero{suffix}.svg").write_text(
            render_hero(theme), encoding="utf-8"
        )
        (ASSETS / f"stats{suffix}.svg").write_text(
            render_stats(stats, theme), encoding="utf-8"
        )
        (ASSETS / f"langs{suffix}.svg").write_text(
            render_langs(stats, theme), encoding="utf-8"
        )

    print(
        f"Generated 6 SVG cards for {USERNAME}: "
        f"repos={stats['public_repos']} stars={stats['stars']} "
        f"contribs_1y={stats['contributions_1y']} "
        f"bytes={stats['total_bytes']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

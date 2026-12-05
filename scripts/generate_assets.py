#!/usr/bin/env python3
"""Deterministic, Chromium-calibrated SVG + JSON data generator for Vikalp-Sharma's profile.

Supports `--fetch-github` to pull live repository counts and language byte totals from the GitHub API.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

FONT_SANS = (
    "-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,Helvetica,Arial,sans-serif"
)
FONT_MONO = (
    "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
)

# Verified GitHub baseline (refreshed dynamically when --fetch-github is passed)
DEFAULT_STATS = {
    "repo_count": 20,
    "total_bytes": 2699357,
    "language_count": 12,
    "languages": [
        {"name": "Python", "short": "Py", "pct": 42.0, "dark": "#38BDF8", "light": "#0284C7"},
        {"name": "HTML/UI", "short": "HTML", "pct": 23.1, "dark": "#F472B6", "light": "#DB2777"},
        {"name": "Rust", "short": "Rust", "pct": 18.2, "dark": "#FB923C", "light": "#EA580C"},
        {"name": "GDScript", "short": "GD", "pct": 5.4, "dark": "#A78BFA", "light": "#6D28D9"},
        {"name": "C/C++/GLSL", "short": "C/C++", "pct": 4.7, "dark": "#34D399", "light": "#059669"},
        {"name": "Shell/Java/Bat", "short": "Other", "pct": 6.6, "dark": "#94A3B8", "light": "#64748B"},
    ],
}

FOCUS_TICKER = [
    "ORTHO-EKR · forbid(unsafe_code) PQC",
    "Mx5ic v2 · 6-Band Wiener ANC + DSP",
    "DarkMaxxer · Local Rust 70B+ IDE",
    "MXCP · 441-Tool Semantic CDP MCP",
    "HdnS & MAIX · 3D RL + 57-Ch Lab",
]

WHOAMI_ROWS = [
    (
        "Systems, PQC & Audio DSP",
        "Rust, Pure-C Wayland, OpenGL 3.3 & Wiener ANC",
        "#38BDF8",
        "#0284C7",
        "systems",
    ),
    (
        "Local AI, MCP & RL Agents",
        "441-tool CDP server, GGUF IDE & GDScript DQNs",
        "#818CF8",
        "#4F46E5",
        "ai",
    ),
    (
        "Embedded & Edge Hardware",
        "RP2040 PIO, ESP32, SSD1306 & Serial Buses",
        "#34D399",
        "#059669",
        "embedded",
    ),
]

SYSTEM_PROJECTS = [
    ("ORTHO-EKR", "Rust", "5-layer PQC ratchet · forbid(unsafe_code)", "https://github.com/Vikalp-Sharma/ORTHO-EKR"),
    ("Mx5ic v2", "Rust", "Zero-alloc RT DSP · 0.58B Conformer", "https://github.com/Vikalp-Sharma/Mx5ic"),
    ("DarkMaxxer 2.0", "Rust + Py", "Local AI IDE · 70B+ GGUF / AirLLM", "https://github.com/Vikalp-Sharma/DarkMaxxer"),
    ("MaxPaper", "Pure C", "Wayland wlr-layer-shell video daemon", "https://github.com/Vikalp-Sharma/MaxPaper"),
]

AI_PROJECTS = [
    ("MXCP", "Python", "FastMCP 2.0 · 441 semantic CDP tools", "https://github.com/Vikalp-Sharma/MXCP"),
    ("MAIX", "HTML / JS", "57-chapter AI, RL & Voice lab academy", "https://github.com/Vikalp-Sharma/MAIX"),
    ("HdnS", "GDScript", "Godot 4 tri-window 3D multi-agent DQN", "https://github.com/Vikalp-Sharma/HdnS"),
    ("AIT", "Python", "Offline MFCC audio, gesture & text ML", "https://github.com/Vikalp-Sharma/AIT"),
]

EMBEDDED_MODULES = [
    ("EX20", "UART Bridge", "https://github.com/Vikalp-Sharma/EX20"),
    ("Olesm", "SSD1306 OLED", "https://github.com/Vikalp-Sharma/Olesm"),
    ("NPXLM", "RP2040 PIO RGB", "https://github.com/Vikalp-Sharma/NPXLM"),
    ("Maxstick", "Analog Stick", "https://github.com/Vikalp-Sharma/Maxstick"),
    ("MexDex", "Macropad HID", "https://github.com/Vikalp-Sharma/MexDex"),
    ("PyAlert", "Serial Alerts", "https://github.com/Vikalp-Sharma/PyAlert"),
]

CORE_SKILLS = [
    "Rust",
    "Python",
    "C / C++",
    "GDScript",
    "GLSL / OpenGL",
    "Wayland",
    "FastMCP / CDP",
    "Post-Quantum Crypto",
    "Real-Time DSP",
    "ROS & Robotics",
    "ESP32 / RP2040",
    "Scikit-Learn",
    "Flask",
    "Godot 4",
    "Prompt Engineering",
]

BUTTONS = [
    {
        "file": "btn-github.svg",
        "label": "GitHub",
        "title": "Vikalp-Sharma on GitHub",
        "href": "https://github.com/Vikalp-Sharma/",
        "icon": (
            '<path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59'
            '.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94'
            '-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82'
            '.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95'
            ' 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82'
            '.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82'
            '.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95'
            '.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38'
            'A8.01 8.01 0 0016 8c0-4.42-3.58-8-8-8z"/>'
        ),
    },
    {
        "file": "btn-linkedin.svg",
        "label": "LinkedIn",
        "title": "Vikalp Sharma on LinkedIn",
        "href": "https://www.linkedin.com/in/vikalp-sharma-170ba5356/",
        "icon": (
            '<rect width="16" height="16" rx="3" fill="none" stroke="currentColor" '
            'stroke-opacity="0.88" stroke-width="1.5"/>'
            '<text x="8" y="11.8" text-anchor="middle" fill="currentColor" '
            'font-family="Arial,sans-serif" font-size="10" font-weight="bold">in</text>'
        ),
    },
    {
        "file": "btn-instagram.svg",
        "label": "Instagram",
        "title": "@m4xcyan on Instagram",
        "href": "https://instagram.com/m4xcyan/",
        "icon": (
            '<rect x="0.5" y="0.5" width="15" height="15" rx="4" fill="none" '
            'stroke="currentColor" stroke-width="1.5"/>'
            '<circle cx="8" cy="8" r="3.4" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            '<circle cx="12.2" cy="3.8" r="1" fill="currentColor"/>'
        ),
    },
    {
        "file": "btn-org.svg",
        "label": "Organisation",
        "title": "Vikalp-SMXF Organisation",
        "href": "https://github.com/Vikalp-SMXF/",
        "icon": (
            '<path d="M3 1v14h4v-3h2v3h4V1H3zm2 11H4v-1h1v1zm0-3H4V8h1v1z'
            'm0-3H4V5h1v1zm3 3H7V8h1v1zm0-3H7V5h1v1zm3 6h-1v-1h1v1z'
            'm0-3h-1V8h1v1zm0-3h-1V5h1v1z"/>'
        ),
    },
    {
        "file": "btn-mail.svg",
        "label": "Email",
        "title": "Email m4xcyan@gmail.com",
        "href": "mailto:m4xcyan@gmail.com",
        "icon": (
            '<rect x="0.5" y="2" width="15" height="12" rx="2.2" fill="none" '
            'stroke="currentColor" stroke-width="1.5"/>'
            '<path d="M1.6 3.5 L8 8.6 L14.4 3.5" fill="none" stroke="currentColor" '
            'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    },
    {
        "file": "btn-live.svg",
        "label": "Interactive UI",
        "title": "Launch Cursor-Reactive Interactive UI",
        "href": "https://vikalp-sharma.github.io/Vikalp-Sharma/",
        "icon": (
            '<polygon points="4,2 14,8 4,14" fill="none" stroke="currentColor" '
            'stroke-width="1.5" stroke-linejoin="round"/>'
        ),
    },
]


@dataclass(frozen=True)
class ThemePalette:
    name: str
    canvas: str
    win_bg: str
    win_op: str
    title_bg: str
    title_op: str
    card_bg: str
    card_op: str
    tile_bg: str
    tile_op: str
    inset_bg: str
    inset_op: str
    pill_bg: str
    pill_op: str
    border: str
    border_op: str
    specular_op: str
    grid_color: str
    grid_op: str
    text_hi: str
    text_mid: str
    text_lo: str
    text_pill: str
    ag_stops: tuple[str, str, str, str]
    beam: tuple[str, str]
    aurora_op: tuple[str, str, str]
    shimmer: str
    shimmer_op: str
    badge_bg: str
    badge_fg: str
    badge_stroke: str
    cursor: str
    dot_live: str
    dot_repo: str
    noise_op: str
    sheen_op: str
    scan_color: str
    scan_op: str
    use_shadow: bool


DARK = ThemePalette(
    name="dark",
    canvas="#030712",
    win_bg="#0B1120",
    win_op="0.88",
    title_bg="#0F172A",
    title_op="0.82",
    card_bg="#0F172A",
    card_op="0.78",
    tile_bg="#131D33",
    tile_op="0.84",
    inset_bg="#070D19",
    inset_op="0.92",
    pill_bg="#182235",
    pill_op="0.90",
    border="#FFFFFF",
    border_op="0.10",
    specular_op="0.15",
    grid_color="#94A3B8",
    grid_op="0.06",
    text_hi="#F8FAFC",
    text_mid="#CBD5E1",
    text_lo="#94A3B8",
    text_pill="#CBD5E1",
    ag_stops=("#38BDF8", "#818CF8", "#34D399", "#F472B6"),
    beam=("#38BDF8", "#818CF8"),
    aurora_op=("0.18", "0.14", "0.11"),
    shimmer="#FFFFFF",
    shimmer_op="0.20",
    badge_bg="#0EA5E9",
    badge_fg="#38BDF8",
    badge_stroke="#38BDF8",
    cursor="#22D3EE",
    dot_live="#10B981",
    dot_repo="#38BDF8",
    noise_op="0.018",
    sheen_op="0.04",
    scan_color="#FFFFFF",
    scan_op="0.013",
    use_shadow=False,
)

LIGHT = ThemePalette(
    name="light",
    canvas="#FFFFFF",
    win_bg="#F8FAFC",
    win_op="0.97",
    title_bg="#F1F5F9",
    title_op="0.96",
    card_bg="#FFFFFF",
    card_op="0.98",
    tile_bg="#F8FAFC",
    tile_op="0.98",
    inset_bg="#F1F5F9",
    inset_op="0.94",
    pill_bg="#F1F5F9",
    pill_op="0.98",
    border="#0F172A",
    border_op="0.095",
    specular_op="0.85",
    grid_color="#334155",
    grid_op="0.045",
    text_hi="#0F172A",
    text_mid="#334155",
    text_lo="#475569",
    text_pill="#334155",
    ag_stops=("#0284C7", "#4F46E5", "#059669", "#DB2777"),
    beam=("#0284C7", "#4F46E5"),
    aurora_op=("0.075", "0.06", "0.045"),
    shimmer="#0F172A",
    shimmer_op="0.08",
    badge_bg="#0284C7",
    badge_fg="#0369A1",
    badge_stroke="#0284C7",
    cursor="#0284C7",
    dot_live="#059669",
    dot_repo="#0284C7",
    noise_op="0.006",
    sheen_op="0.22",
    scan_color="#0F172A",
    scan_op="0.006",
    use_shadow=True,
)


def fetch_github_stats(username: str = "Vikalp-Sharma") -> dict[str, Any]:
    """Fetch live repository and language byte statistics from the GitHub REST API."""
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Vikalp-Sharma-Profile-Gen"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    def get_json(url: str) -> Any:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    repos = get_json(f"https://api.github.com/users/{username}/repos?per_page=100")
    totals: dict[str, int] = {}
    repo_meta: dict[str, dict[str, Any]] = {}
    for repo in repos:
        repo_meta[repo["name"]] = {
            "stars": int(repo.get("stargazers_count", 0)),
            "kb": int(repo.get("size", 0)),
            "pushed_at": repo.get("pushed_at", ""),
            "full_desc": repo.get("description") or "",
        }
        langs = get_json(repo["languages_url"])
        for lang, b in langs.items():
            totals[lang] = totals.get(lang, 0) + int(b)

    total_bytes = sum(totals.values()) or 1
    py_b = totals.get("Python", 0)
    html_b = totals.get("HTML", 0) + totals.get("CSS", 0)
    rust_b = totals.get("Rust", 0)
    gd_b = totals.get("GDScript", 0)
    c_b = totals.get("C", 0) + totals.get("C++", 0) + totals.get("GLSL", 0)
    other_b = max(0, total_bytes - (py_b + html_b + rust_b + gd_b + c_b))

    def pct(val: int) -> float:
        return round(val * 100.0 / total_bytes, 1)

    return {
        "repo_count": len(repos),
        "total_bytes": total_bytes,
        "language_count": len(totals),
        "repo_meta": repo_meta,
        "languages": [
            {"name": "Python", "short": "Py", "pct": pct(py_b), "dark": "#38BDF8", "light": "#0284C7"},
            {"name": "HTML/UI", "short": "HTML", "pct": pct(html_b), "dark": "#F472B6", "light": "#DB2777"},
            {"name": "Rust", "short": "Rust", "pct": pct(rust_b), "dark": "#FB923C", "light": "#EA580C"},
            {"name": "GDScript", "short": "GD", "pct": pct(gd_b), "dark": "#A78BFA", "light": "#6D28D9"},
            {"name": "C/C++/GLSL", "short": "C/C++", "pct": pct(c_b), "dark": "#34D399", "light": "#059669"},
            {"name": "Shell/Java/Bat", "short": "Other", "pct": pct(other_b), "dark": "#94A3B8", "light": "#64748B"},
        ],
    }


def measure_text_widths(items: list[dict[str, Any]]) -> dict[str, float]:
    """Measure exact SVG text bounding widths using headless Chromium."""
    chrome_path = "/home/kairo/.local/bin/google-chrome"
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            launch_kwargs: dict[str, Any] = {"headless": True}
            if os.path.exists(chrome_path):
                launch_kwargs["executable_path"] = chrome_path
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page()
            svg_nodes = []
            for idx, item in enumerate(items):
                t = html.escape(item["text"])
                ff = item["font_family"]
                fs = item["font_size"]
                fw = item.get("font_weight", "500")
                svg_nodes.append(
                    f'<text id="m{idx}" x="0" y="20" font-family="{ff}" '
                    f'font-size="{fs}" font-weight="{fw}">{t}</text>'
                )
            doc = (
                '<!doctype html><html><body><svg xmlns="http://www.w3.org/2000/svg" '
                f'width="1200" height="200">{"".join(svg_nodes)}</svg></body></html>'
            )
            page.set_content(doc)
            widths: list[float] = page.evaluate(
                """(count) => {
                    const out = [];
                    for (let i = 0; i < count; i++) {
                        out.push(document.getElementById('m' + i).getComputedTextLength());
                    }
                    return out;
                }""",
                len(items),
            )
            browser.close()
            return {items[i]["key"]: round(widths[i], 2) for i in range(len(items))}
    except Exception as exc:
        print(f"[warn] Chromium measurement fallback ({exc})")
        out = {}
        for item in items:
            scale = 0.58 if "monospace" in item["font_family"] else 0.54
            out[item["key"]] = round(len(item["text"]) * float(item["font_size"]) * scale, 2)
        return out


def render_domain_icon(kind: str, x: float, y: float, color: str) -> str:
    """Render a crisp 12x12 vector domain icon positioned at (x, y)."""
    icons = {
        "shield": (
            f'<path d="M6 0.8 L10.6 2.6 V6.1 C10.6 8.8 8.6 10.6 6 11.5 '
            f'C3.4 10.6 1.4 8.8 1.4 6.1 V2.6 Z" fill="none" stroke="{color}" '
            f'stroke-width="1.25" stroke-linejoin="round"/>'
        ),
        "spark": (
            f'<path d="M6 0.6 L7.3 4.7 L11.4 6 L7.3 7.3 L6 11.4 L4.7 7.3 '
            f'L0.6 6 L4.7 4.7 Z" fill="none" stroke="{color}" stroke-width="1.25" '
            f'stroke-linejoin="round"/>'
        ),
        "cpu": (
            f'<rect x="3" y="3" width="6" height="6" rx="1.2" fill="none" '
            f'stroke="{color}" stroke-width="1.2"/>'
            f'<path d="M4.8 1v2 M7.2 1v2 M4.8 9v2 M7.2 9v2 '
            f'M1 4.8h2 M1 7.2h2 M9 4.8h2 M9 7.2h2" stroke="{color}" '
            f'stroke-width="1.2" stroke-linecap="round"/>'
        ),
        "layers": (
            f'<path d="M6 1.1 L10.9 3.6 L6 6.1 L1.1 3.6 Z M1.1 6.3 L6 8.8 L10.9 6.3 '
            f'M1.1 8.9 L6 11.4 L10.9 8.9" fill="none" stroke="{color}" '
            f'stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    }
    return f'<g transform="translate({x:.1f}, {y:.1f})">{icons[kind]}</g>'


def slot_keytimes(slot: int, total: int = 4) -> tuple[str, str]:
    """Return (keyTimes, opacity_values) for a smooth active card highlight cycle."""
    w = 1.0 / total
    s = slot * w
    peak_in = s + w * 0.18
    peak_out = s + w * 0.82
    end = s + w
    if slot == 0:
        kt = f"0;{peak_in:.4f};{peak_out:.4f};{end:.4f};1"
        vals = "0.22;1;1;0.22;0.22"
    elif slot == total - 1:
        kt = f"0;{s:.4f};{peak_in:.4f};{peak_out:.4f};1"
        vals = "0.22;0.22;1;1;0.22"
    else:
        kt = f"0;{s:.4f};{peak_in:.4f};{peak_out:.4f};{end:.4f};1"
        vals = "0.22;0.22;1;1;0.22;0.22"
    return kt, vals


def pack_pills(items: list[str], widths: dict[str, float], key_prefix: str, max_w: float, pad_x: float = 18.0, gap: float = 7.0) -> list[list[tuple[str, float]]]:
    """Pack pill labels cleanly inside max_w without overflow."""
    rows: list[list[tuple[str, float]]] = []
    cur: list[tuple[str, float]] = []
    cur_w = 0.0
    for item in items:
        pw = round(widths[f"{key_prefix}:{item}"] + pad_x, 1)
        need = pw if not cur else cur_w + gap + pw
        if need <= max_w:
            cur.append((item, pw))
            cur_w = need
        else:
            rows.append(cur)
            cur = [(item, pw)]
            cur_w = pw
    if cur:
        rows.append(cur)
    return rows


def build_hero_svg(theme: ThemePalette, widths: dict[str, float], stats: dict[str, Any]) -> str:
    """Render the unified 1200x624 profile terminal SVG with real GitHub data and optical SMIL animations."""
    t = theme
    W, H = 1200, 624
    win_h = H - 36  # 588 -> y=18..606
    content_bottom = 588
    left_x, left_w = 42, 380
    cx, cw = 446, 716
    inner_pad = 15

    ds_attr = ' filter="url(#ds)"' if t.use_shadow else ""
    mb_str = f"{stats['total_bytes'] / 1_000_000:.2f} MB"
    badge_repos_text = f"{stats['repo_count']} REPOS · {mb_str}"
    badge_skills_text = f"50 SKILLS · {stats['language_count']} LANGS"

    role_text = "Researcher at CloudTale"
    role_w = max(218.0, round(widths["role"] + 46.0, 1))
    role_x = float(left_x)
    role_text_x = role_x + 24.0 + (role_w - 24.0) / 2.0

    skills_badge_w = round(widths["badge_skills"] + 34.0, 1)
    repos_badge_w = round(widths["badge_repos"] + 34.0, 1)
    skills_badge_x = 1162.0 - skills_badge_w
    repos_badge_x = skills_badge_x - 8.0 - repos_badge_w

    # Right Pane Cards (exact sum = 588 - 72 = 516px)
    # Card 1: 132px (y=72..204), Card 2: 132px (y=215..347), Card 3: 106px (y=358..464), Card 4: 113px (y=475..588)
    card_specs = [
        {"y": 72, "h": 132, "title": "Flagship Systems & Audio DSP", "tag": "Rust · C · Wayland", "icon": "shield", "dark": "#38BDF8", "light": "#0284C7", "begin": "0.0s", "slot": 0},
        {"y": 215, "h": 132, "title": "AI Tooling, MCP & 3D RL", "tag": "Python · GDScript · HTML", "icon": "spark", "dark": "#A78BFA", "light": "#6D28D9", "begin": "1.1s", "slot": 1},
        {"y": 358, "h": 106, "title": "Embedded Hardware & Firmware", "tag": "RP2040 · ESP32 · AVR", "icon": "cpu", "dark": "#34D399", "light": "#059669", "begin": "2.2s", "slot": 2},
        {"y": 475, "h": 113, "title": "Core Engineering Stack & Skills", "tag": "50 Verified Skills", "icon": "layers", "dark": "#F472B6", "light": "#DB2777", "begin": "3.3s", "slot": 3},
    ]

    card_clips = []
    card_defs = []
    cards_svg = []

    def card_shell(idx: int, spec: dict[str, Any], body_svg: str) -> str:
        cy, ch = spec["y"], spec["h"]
        accent = spec["dark"] if t.name == "dark" else spec["light"]
        card_clips.append(
            f'<clipPath id="cc{idx}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12"/></clipPath>'
        )
        card_defs.append(
            f'<linearGradient id="cbeam{idx}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{accent}" stop-opacity="0"/>'
            f'<stop offset="50%" stop-color="{accent}" stop-opacity="0.95"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
            f'</linearGradient>'
            f'<radialGradient id="cglow{idx}" cx="8%" cy="0%" r="55%">'
            f'<stop offset="0%" stop-color="{accent}" stop-opacity="{"0.12" if t.name == "dark" else "0.07"}"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        tag_text = spec["tag"]
        tag_w = round(widths[f"ctag:{tag_text}"] + 20.0, 1)
        tag_x = cx + cw - inner_pad - tag_w
        act_kt, act_vals = slot_keytimes(spec["slot"], 4)
        glow_vals = act_vals.replace("0.22", "0")
        icon_svg = render_domain_icon(spec["icon"], cx + inner_pad + 4, cy + 13.5, accent)

        return f'''  <g class="hover-card">
    <rect class="card-bg" x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="{t.card_bg}" fill-opacity="{t.card_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"{ds_attr}/>
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="url(#cglow{idx})" opacity="0" clip-path="url(#cc{idx})">
      <animate attributeName="opacity" values="{glow_vals}" keyTimes="{act_kt}" dur="16s" repeatCount="indefinite"/>
    </rect>
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1" opacity="0.22">
      <animate attributeName="opacity" values="{act_vals}" keyTimes="{act_kt}" dur="16s" repeatCount="indefinite"/>
    </rect>
    <line x1="{cx + 14}" y1="{cy + 0.8}" x2="{cx + cw - 14}" y2="{cy + 0.8}" stroke="{t.border}" stroke-opacity="{"0.08" if t.name == "dark" else "0.75"}" stroke-width="0.7" stroke-linecap="round"/>
    <line x1="{cx + 14}" y1="{cy + 0.8}" x2="{cx + 190}" y2="{cy + 0.8}" stroke="{accent}" stroke-opacity="0.82" stroke-width="1.7" stroke-linecap="round"/>
    <rect x="250" y="{cy}" width="200" height="1.8" fill="url(#cbeam{idx})" clip-path="url(#cc{idx})">
      <animate attributeName="x" values="250;1220" begin="{spec["begin"]}" dur="5.2s" repeatCount="indefinite"/>
    </rect>
    <rect x="{cx + inner_pad}" y="{cy + 9.5}" width="20" height="20" rx="6" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.34" stroke-width="0.65"/>
    {icon_svg}
    <text x="{cx + inner_pad + 27}" y="{cy + 23.5}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="12.6" font-weight="700">{html.escape(spec["title"])}</text>
    <circle cx="{tag_x - 11:.1f}" cy="{cy + 19.5}" r="3" fill="{accent}">
      <animate attributeName="opacity" values="{act_vals}" keyTimes="{act_kt}" dur="16s" repeatCount="indefinite"/>
    </circle>
    <rect x="{tag_x:.1f}" y="{cy + 10.5}" width="{tag_w:.1f}" height="18" rx="9" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.34" stroke-width="0.65"/>
    <text x="{tag_x + tag_w / 2:.1f}" y="{cy + 22.8}" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="9.8" font-weight="600">{html.escape(tag_text)}</text>
    {body_svg}
  </g>'''

    def build_project_grid(projects: list[tuple[str, str, str, str]], base_y: int, accent_dark: str, accent_light: str) -> str:
        tile_w = (cw - 2 * inner_pad - 8) / 2  # 339px each
        tile_h = 39
        accent = accent_dark if t.name == "dark" else accent_light
        out = []
        for idx, (name, lang, desc, _) in enumerate(projects):
            col = idx % 2
            row = idx // 2
            tx = cx + inner_pad + col * (tile_w + 8)
            ty = base_y + row * (tile_h + 6)
            lw = round(widths[f"plang:{lang}"] + 14.0, 1)
            lx = tx + tile_w - 8 - lw
            out.append(
                f'<g class="hover-tile">'
                f'<rect x="{tx + 1:.1f}" y="{ty + 2.5:.1f}" width="{tile_w:.1f}" height="{tile_h}" rx="8.5" fill="#000000" fill-opacity="{"0.28" if t.name == "dark" else "0.05"}"/>'
                f'<rect class="tile-bg" x="{tx:.1f}" y="{ty:.1f}" width="{tile_w:.1f}" height="{tile_h}" rx="8.5" '
                f'fill="{t.tile_bg}" fill-opacity="{t.tile_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>'
                f'<line x1="{tx + 10:.1f}" y1="{ty + 0.7:.1f}" x2="{tx + tile_w - 10:.1f}" y2="{ty + 0.7:.1f}" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.6" stroke-linecap="round"/>'
                f'<text x="{tx + 10:.1f}" y="{ty + 15.5:.1f}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="11.6" font-weight="700">{html.escape(name)}</text>'
                f'<rect x="{lx:.1f}" y="{ty + 5.5:.1f}" width="{lw:.1f}" height="14.5" rx="7.25" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.30" stroke-width="0.55"/>'
                f'<text x="{lx + lw / 2:.1f}" y="{ty + 15.5:.1f}" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="8.8" font-weight="600">{html.escape(lang)}</text>'
                f'<text x="{tx + 10:.1f}" y="{ty + 30.5:.1f}" fill="{t.text_lo}" font-family="{FONT_SANS}" font-size="10.2" font-weight="500">{html.escape(desc)}</text>'
                f'</g>'
            )
        return "".join(out)

    # Card 1 & Card 2 bodies
    cards_svg.append(card_shell(1, card_specs[0], build_project_grid(SYSTEM_PROJECTS, 110, "#38BDF8", "#0284C7")))
    cards_svg.append(card_shell(2, card_specs[1], build_project_grid(AI_PROJECTS, 253, "#A78BFA", "#6D28D9")))

    # Card 3: 6 Embedded hardware modules in a clean 3x2 grid
    mcu_out = []
    mcu_w = (cw - 2 * inner_pad - 16) / 3  # ~223px each
    mcu_h = 25
    mcu_accent = "#34D399" if t.name == "dark" else "#059669"
    for idx, (m_name, m_role, _) in enumerate(EMBEDDED_MODULES):
        col = idx % 3
        row = idx // 3
        mx = cx + inner_pad + col * (mcu_w + 8)
        my = 396 + row * (mcu_h + 6)
        mcu_out.append(
            f'<g class="hover-tile">'
            f'<rect class="tile-bg" x="{mx:.1f}" y="{my:.1f}" width="{mcu_w:.1f}" height="{mcu_h}" rx="7.5" '
            f'fill="{t.tile_bg}" fill-opacity="{t.tile_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>'
            f'<circle cx="{mx + 11:.1f}" cy="{my + 12.5:.1f}" r="2.5" fill="{mcu_accent}"/>'
            f'<text x="{mx + 19:.1f}" y="{my + 16.2:.1f}" fill="{t.text_hi}" font-family="{FONT_MONO}" font-size="10.6" font-weight="700">{html.escape(m_name)}</text>'
            f'<text x="{mx + mcu_w - 9:.1f}" y="{my + 16.0:.1f}" text-anchor="end" fill="{t.text_lo}" font-family="{FONT_SANS}" font-size="10.0" font-weight="500">{html.escape(m_role)}</text>'
            f'</g>'
        )
    cards_svg.append(card_shell(3, card_specs[2], "".join(mcu_out)))

    # Card 4: High-signal core stack & skills (2 clean balanced rows)
    skill_rows = pack_pills(CORE_SKILLS, widths, "cskill", cw - 2 * inner_pad, pad_x=18.0, gap=6.0)
    assert len(skill_rows) <= 2, f"Core skills wrapped to {len(skill_rows)} rows"
    skill_out = []
    for r_idx, row in enumerate(skill_rows):
        px = float(cx + inner_pad)
        py = float(516 + r_idx * 29)
        for s_name, pw in row:
            skill_out.append(
                f'<g class="hover-pill">'
                f'<rect class="pill-bg" x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="23" rx="11.5" '
                f'fill="{t.pill_bg}" fill-opacity="{t.pill_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.7"/>'
                f'<text x="{px + pw / 2:.1f}" y="{py + 15.2:.1f}" text-anchor="middle" fill="{t.text_pill}" font-family="{FONT_SANS}" font-size="10.8" font-weight="500">{html.escape(s_name)}</text>'
                f'</g>'
            )
            px += pw + 6.0
    cards_svg.append(card_shell(4, card_specs[3], "".join(skill_out)))

    # Vertical slot ticker (20s loop, 5 items -> 4s per item)
    ticker_items = []
    counter_items = []
    n_items = len(FOCUS_TICKER)
    slot_h = 26
    for i, item in enumerate(FOCUS_TICKER):
        s = i / n_items
        enter = s + 0.025
        hold_end = s + 0.175
        exit_end = s + 0.200
        if i == 0:
            t_kt = f"0;{hold_end:.4f};{exit_end:.4f};0.9750;1"
            t_vals = f"0 0;0 0;0 -{slot_h};0 {slot_h};0 0"
            t_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1"
            o_kt = f"0;{hold_end:.4f};{exit_end:.4f};0.9750;1"
            o_vals = "1;1;0;0;1"
            o_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1"
            c_kt = f"0;{exit_end:.4f};1"
            c_vals = "1;0;0"
            init_y, init_op = 0, 1
        else:
            t_kt = f"0;{s:.4f};{enter:.4f};{hold_end:.4f};{exit_end:.4f};1"
            t_vals = f"0 {slot_h};0 {slot_h};0 0;0 0;0 -{slot_h};0 {slot_h}"
            t_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1;0 0 1 1"
            o_kt = f"0;{s:.4f};{enter:.4f};{hold_end:.4f};{exit_end:.4f};1"
            o_vals = "0;0;1;1;0;0"
            o_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1;0 0 1 1"
            c_kt = f"0;{s:.4f};{exit_end:.4f};1" if i < n_items - 1 else f"0;{s:.4f};1"
            c_vals = "0;1;0;0" if i < n_items - 1 else "0;1;1"
            init_y, init_op = slot_h, 0

        ticker_items.append(
            f'''    <g opacity="{init_op}" transform="translate(0,{init_y})">
      <animateTransform attributeName="transform" type="translate" values="{t_vals}" keyTimes="{t_kt}" calcMode="spline" keySplines="{t_splines}" dur="20s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="{o_vals}" keyTimes="{o_kt}" calcMode="spline" keySplines="{o_splines}" dur="20s" repeatCount="indefinite"/>
      <text x="84" y="205.5" fill="url(#ag)" font-family="{FONT_MONO}" font-size="11.6" font-weight="600">{html.escape(item)}</text>
    </g>'''
        )
        counter_items.append(
            f'<text x="{left_x + left_w - 12}" y="205" text-anchor="end" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="9.5" opacity="{1 if i == 0 else 0}">0{i + 1}/0{n_items}'
            f'<animate attributeName="opacity" values="{c_vals}" keyTimes="{c_kt}" calcMode="discrete" dur="20s" repeatCount="indefinite"/>'
            f'</text>'
        )

    # $ whoami rows
    whoami_svg = []
    for i, (title, sub, c_dark, c_light, _) in enumerate(WHOAMI_ROWS):
        ry = 281 + i * 38
        col = c_dark if t.name == "dark" else c_light
        if i == 0:
            w_kt, w_vals = "0;0.28;0.35;0.95;1", "1;1;0.28;0.28;1"
        elif i == 1:
            w_kt, w_vals = "0;0.31;0.36;0.62;0.68;1", "0.28;0.28;1;1;0.28;0.28"
        else:
            w_kt, w_vals = "0;0.64;0.70;0.96;1", "0.28;0.28;1;1;0.28"
        whoami_svg.append(
            f'  <g>\n'
            f'    <text x="64" y="{ry}" fill="{col}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">&gt;'
            f'<animate attributeName="opacity" values="{w_vals}" keyTimes="{w_kt}" dur="9s" repeatCount="indefinite"/></text>\n'
            f'    <text x="78" y="{ry}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600">{html.escape(title)}</text>\n'
            f'    <text x="78" y="{ry + 14}" fill="{t.text_lo}" font-family="{FONT_SANS}" font-size="10.2">{html.escape(sub)}</text>\n'
            f'  </g>'
        )

    # Language Footprint Bar + Telemetry Card (bottom-left y=402..588, h=186)
    tel_y = 402
    tel_h = content_bottom - tel_y
    bar_x, bar_y, bar_w, bar_h = 58.0, 434.0, float(left_w - 32), 8.0
    segs_svg = []
    sx = bar_x
    for idx, lang in enumerate(stats["languages"]):
        sw = round(bar_w * lang["pct"] / 100.0, 1)
        if idx == len(stats["languages"]) - 1:
            sw = round(bar_x + bar_w - sx, 1)
        col = lang["dark"] if t.name == "dark" else lang["light"]
        segs_svg.append(
            f'<rect x="{sx:.1f}" y="{bar_y:.1f}" width="{max(2.0, sw):.1f}" height="{bar_h:.1f}" fill="{col}"/>'
        )
        sx += sw

    legend_svg = []
    for idx, lang in enumerate(stats["languages"]):
        row = idx // 3
        col_i = idx % 3
        lx = 58.0 + col_i * 116.0
        ly = 459.0 + row * 17.0
        col = lang["dark"] if t.name == "dark" else lang["light"]
        legend_svg.append(
            f'<circle cx="{lx + 3:.1f}" cy="{ly - 3.5:.1f}" r="3" fill="{col}"/>'
            f'<text x="{lx + 10:.1f}" y="{ly:.1f}" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="9.8" font-weight="500">{lang["short"]} {lang["pct"]:.1f}%</text>'
        )

    tel_rows = [
        ("org", "Vikalp-SMXF (SMXF)", t.text_hi, "600", FONT_SANS),
        ("focus", "Systems · PQC · Audio DSP · AI · MCU", t.text_mid, "500", FONT_SANS),
        ("mail", "m4xcyan@gmail.com", t.badge_fg, "600", FONT_MONO),
    ]
    tel_rows_svg = []
    for i, (k, v, vc, fw, ff) in enumerate(tel_rows):
        ry = 514 + i * 25
        div = (
            f'<line x1="58" y1="{ry + 8.5}" x2="{left_x + left_w - 16}" y2="{ry + 8.5}" stroke="{t.border}" stroke-opacity="0.06" stroke-width="0.6"/>'
            if i < len(tel_rows) - 1
            else ""
        )
        tel_rows_svg.append(
            f'<text x="58" y="{ry}" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="11.0">-&gt; {k}</text>'
            f'<text x="126" y="{ry}" fill="{vc}" font-family="{ff}" font-size="11.4" font-weight="{fw}">{html.escape(v)}</text>'
            f'{div}'
        )

    ag0, ag1, ag2, ag3 = t.ag_stops
    b0, b1 = t.beam
    ao0, ao1, ao2 = t.aurora_op
    w_color0 = WHOAMI_ROWS[0][2] if t.name == "dark" else WHOAMI_ROWS[0][3]
    w_color1 = WHOAMI_ROWS[1][2] if t.name == "dark" else WHOAMI_ROWS[1][3]
    w_color2 = WHOAMI_ROWS[2][2] if t.name == "dark" else WHOAMI_ROWS[2][3]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>Vikalp Sharma — Systems, AI &amp; Embedded Engineering Profile</title>
<defs>
  <style>
    .hover-card, .hover-tile, .hover-pill {{ cursor: pointer; }}
    .hover-card .card-bg, .hover-tile .tile-bg, .hover-pill .pill-bg {{
      transition: fill-opacity 0.22s ease, stroke-opacity 0.22s ease, stroke 0.22s ease, transform 0.22s ease;
    }}
    .hover-card:hover .card-bg {{
      fill-opacity: 0.96;
      stroke: {t.badge_fg};
      stroke-opacity: 0.45;
    }}
    .hover-tile:hover .tile-bg {{
      fill-opacity: 1;
      stroke: {t.badge_fg};
      stroke-opacity: 0.68;
    }}
    .hover-pill:hover .pill-bg {{
      fill-opacity: 1;
      stroke: {t.badge_fg};
      stroke-opacity: 0.62;
    }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; transition: none !important; }}
    }}
  </style>
  <!-- Flowing Multi-Stop Accent Gradient -->
  <linearGradient id="ag" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{ag0}"><animate attributeName="stop-color" values="{ag0};{ag1};{ag2};{ag3};{ag0}" dur="7s" repeatCount="indefinite"/></stop>
    <stop offset="50%" stop-color="{ag1}"><animate attributeName="stop-color" values="{ag1};{ag2};{ag3};{ag0};{ag1}" dur="7s" repeatCount="indefinite"/></stop>
    <stop offset="100%" stop-color="{ag2}"><animate attributeName="stop-color" values="{ag2};{ag3};{ag0};{ag1};{ag2}" dur="7s" repeatCount="indefinite"/></stop>
  </linearGradient>

  <!-- Traveling Header Energy Beam -->
  <linearGradient id="beam" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{b0}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{b0}" stop-opacity="0.95"/>
    <stop offset="100%" stop-color="{b1}" stop-opacity="0"/>
  </linearGradient>

  <!-- Soft Aurora Mesh Gradients -->
  <radialGradient id="gb" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#0EA5E9" stop-opacity="{ao0}"/><stop offset="100%" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>
  <radialGradient id="gp" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#7C3AED" stop-opacity="{ao1}"/><stop offset="100%" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
  <radialGradient id="ge" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#10B981" stop-opacity="{ao2}"/><stop offset="100%" stop-color="#10B981" stop-opacity="0"/></radialGradient>

  <!-- Precision Engineering Dot Grid -->
  <pattern id="dotgrid" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1.2" cy="1.2" r="0.8" fill="{t.grid_color}" fill-opacity="{t.grid_op}"/>
  </pattern>
  <radialGradient id="gridfade" cx="50%" cy="50%" r="60%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
    <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
  </radialGradient>
  <mask id="gridmask"><rect x="20" y="56" width="1160" height="{win_h - 38}" fill="url(#gridfade)"/></mask>

  <!-- Outer Border Prismatic Shimmer -->
  <linearGradient id="bs" x1="-0.5" y1="0" x2="0.5" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <stop offset="40%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{t.shimmer}" stop-opacity="{t.shimmer_op}"/>
    <stop offset="60%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <animate attributeName="x1" values="-0.5;1.5" dur="4.2s" repeatCount="indefinite"/>
    <animate attributeName="x2" values="0.5;2.5" dur="4.2s" repeatCount="indefinite"/>
  </linearGradient>

  <!-- Role Badge Glint -->
  <linearGradient id="badge_glint" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
    <stop offset="50%" stop-color="#FFFFFF" stop-opacity="{"0.28" if t.name == "dark" else "0.55"}"/>
    <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
  </linearGradient>

  <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FFFFFF" stop-opacity="{t.sheen_op}"/><stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
  <filter id="nf" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n"/></filter>
  <filter id="glow" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3.5"/></filter>
  {"<filter id=\"ds\" x=\"-3%\" y=\"-3%\" width=\"106%\" height=\"108%\"><feDropShadow dx=\"0\" dy=\"2\" stdDeviation=\"4\" flood-color=\"#0F172A\" flood-opacity=\"0.055\"/></filter>" if t.use_shadow else ""}
  <clipPath id="mc"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <clipPath id="badge_clip"><rect x="{role_x:.1f}" y="147" width="{role_w:.1f}" height="27" rx="13.5"/></clipPath>
  <clipPath id="ticker_clip"><rect x="82" y="189" width="290" height="{slot_h}"/></clipPath>
  <clipPath id="prompt_clip"><rect x="{left_x}" y="186" width="{left_w}" height="32" rx="8.5"/></clipPath>
  <clipPath id="bar_clip"><rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="4"/></clipPath>
  {"".join(card_clips)}
  {"".join(card_defs)}
</defs>

<!-- Background Canvas & Drifting Aurora -->
<rect width="{W}" height="{H}" rx="18" fill="{t.canvas}"/>
<g clip-path="url(#mc)">
  <ellipse cx="220" cy="140" rx="340" ry="220" fill="url(#gb)">
    <animate attributeName="cx" values="200;310;240;200" dur="18s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="130;190;110;130" dur="14s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="960" cy="190" rx="320" ry="230" fill="url(#gp)">
    <animate attributeName="cx" values="980;860;950;980" dur="21s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="180;255;160;180" dur="17s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="660" cy="520" rx="300" ry="180" fill="url(#ge)">
    <animate attributeName="cx" values="620;740;660;620" dur="16s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="530;450;540;530" dur="19s" repeatCount="indefinite"/>
  </ellipse>
</g>
<rect width="{W}" height="{H}" rx="18" filter="url(#nf)" opacity="{t.noise_op}" clip-path="url(#mc)"/>

<g clip-path="url(#mc)">
  <!-- Main Terminal Container -->
  <rect x="20" y="18" width="1160" height="{win_h}" rx="14" fill="{t.win_bg}" fill-opacity="{t.win_op}"{ds_attr}/>
  <rect x="20" y="56" width="1160" height="{win_h - 38}" fill="url(#dotgrid)" mask="url(#gridmask)"/>
  <rect x="20" y="18" width="1160" height="{win_h}" rx="14" fill="none" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"/>
  <line x1="36" y1="18.8" x2="1164" y2="18.8" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.8" stroke-linecap="round"/>

  <!-- Window Titlebar -->
  <rect x="20" y="18" width="1160" height="38" rx="14" fill="{t.title_bg}" fill-opacity="{t.title_op}"/>
  <rect x="20" y="42" width="1160" height="14" fill="{t.title_bg}" fill-opacity="{t.title_op}"/>
  <line x1="20" y1="56" x2="1180" y2="56" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>

  <rect x="-220" y="55.1" width="220" height="1.8" fill="url(#beam)" clip-path="url(#mc)">
    <animate attributeName="x" values="-220;1220" dur="4.8s" repeatCount="indefinite"/>
  </rect>

  <circle cx="44" cy="37" r="5" fill="#FF5F57" fill-opacity="0.92"/><circle cx="62" cy="37" r="5" fill="#FEBC2E" fill-opacity="0.92"/><circle cx="80" cy="37" r="5" fill="#28C840" fill-opacity="0.92"/>
  <text x="600" y="41" text-anchor="middle" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="11.8" font-weight="600">vikalp@smxf: ~</text>

  <!-- Titlebar Right Telemetry (clean, zero CloudTale text) -->
  <rect x="{repos_badge_x:.1f}" y="26" width="{repos_badge_w:.1f}" height="22" rx="11" fill="{t.card_bg}" fill-opacity="0.92" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <circle cx="{repos_badge_x + 14:.1f}" cy="37" r="3.2" fill="{t.dot_repo}"/>
  <text x="{repos_badge_x + 24:.1f}" y="40.5" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="10" font-weight="600">{html.escape(badge_repos_text)}</text>

  <rect x="{skills_badge_x:.1f}" y="26" width="{skills_badge_w:.1f}" height="22" rx="11" fill="{t.card_bg}" fill-opacity="0.92" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <circle cx="{skills_badge_x + 14:.1f}" cy="37" r="3.4" fill="{t.dot_live}">
    <animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{skills_badge_x + 14:.1f}" cy="37" r="3.4" fill="none" stroke="{t.dot_live}" stroke-width="0.9" opacity="0">
    <animate attributeName="r" values="3.4;7.5" dur="2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.65;0" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="{skills_badge_x + 24:.1f}" y="40.5" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="10" font-weight="600">{html.escape(badge_skills_text)}</text>

  <!-- ═══ LEFT COLUMN ═══ -->
  <g transform="translate({left_x}, 74)">
    <rect x="0" y="0" width="16" height="16" rx="4.5" fill="{t.badge_bg}" fill-opacity="0.16" stroke="{t.badge_stroke}" stroke-opacity="0.42" stroke-width="0.8"/>
    <path d="M4.5 5.2 L7.5 8 L4.5 10.8 M8.5 10.8 H11.5" fill="none" stroke="{t.badge_fg}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <text x="{left_x + 24}" y="86" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="10.0" font-weight="600" letter-spacing="1.05">SYSTEMS · CRYPTO · DSP · AI · MCU</text>
  <text x="{left_x}" y="123" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="29.5" font-weight="700" letter-spacing="-0.4">I'm Vikalp Sharma</text>
  <rect x="{left_x}" y="132" width="260" height="3.2" rx="1.6" fill="url(#ag)" opacity="{"0.55" if t.name == "dark" else "0.22"}" filter="url(#glow)"/>
  <rect x="{left_x}" y="132" width="260" height="2.6" rx="1.3" fill="url(#ag)" opacity="0.96"/>

  <!-- Blue Role Pill (ONLY place mentioning Researcher at CloudTale) -->
  <rect x="{role_x:.1f}" y="147" width="{role_w:.1f}" height="27" rx="13.5" fill="{t.badge_bg}" fill-opacity="0.14" stroke="{t.badge_stroke}" stroke-opacity="0.50" stroke-width="0.95"/>
  <circle cx="{role_x + 17:.1f}" cy="160.5" r="3.2" fill="{t.badge_fg}"/>
  <circle cx="{role_x + 17:.1f}" cy="160.5" r="3.2" fill="none" stroke="{t.badge_fg}" stroke-width="1" opacity="0">
    <animate attributeName="r" values="3.2;9" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.72;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="{role_text_x:.1f}" y="164.5" text-anchor="middle" fill="{t.badge_fg}" font-family="{FONT_SANS}" font-size="11.8" font-weight="600">{role_text}</text>
  <rect x="-80" y="147" width="64" height="27" fill="url(#badge_glint)" clip-path="url(#badge_clip)">
    <animate attributeName="x" values="-80;320;320" keyTimes="0;0.42;1" dur="4.8s" repeatCount="indefinite"/>
  </rect>

  <!-- Rotating Flagship Focus Ticker -->
  <rect x="{left_x}" y="186" width="{left_w}" height="32" rx="8.5" fill="{t.inset_bg}" fill-opacity="{t.inset_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.75"/>
  <text x="{left_x + 12}" y="205.5" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="12" font-weight="700">&gt;_</text>
  <rect x="{left_x + 32}" y="196" width="2.5" height="12.5" rx="1" fill="{t.cursor}">
    <animate attributeName="opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
  <g clip-path="url(#ticker_clip)">
{chr(10).join(ticker_items)}
  </g>
  {"".join(counter_items)}
  <rect x="{left_x}" y="216.3" width="0" height="1.7" fill="url(#ag)" opacity="0.82" clip-path="url(#prompt_clip)">
    <animate attributeName="width" values="0;{left_w}" dur="4s" repeatCount="indefinite"/>
  </rect>

  <!-- Integrated $ whoami Card -->
  <rect x="{left_x}" y="230" width="{left_w}" height="160" rx="11" fill="{t.inset_bg}" fill-opacity="{t.inset_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"{ds_attr}/>
  <line x1="{left_x + 14}" y1="230.8" x2="{left_x + left_w - 14}" y2="230.8" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.75" stroke-linecap="round"/>
  <line x1="{left_x}" y1="258" x2="{left_x + left_w}" y2="258" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <text x="{left_x + 14}" y="248" fill="{t.badge_fg}" font-family="{FONT_MONO}" font-size="11.2" font-weight="700">$ whoami</text>
  <rect x="{left_x + 76}" y="238.5" width="6.5" height="11.5" rx="1" fill="{t.cursor}">
    <animate attributeName="opacity" values="0.9;0.1;0.9" dur="1.05s" repeatCount="indefinite"/>
  </rect>

  <g transform="translate({left_x + left_w - 110}, 239)">
    <rect x="0" y="5" width="2" height="5" rx="1" fill="{w_color0}"><animate attributeName="height" values="3;9;4;8;3" dur="1.6s" repeatCount="indefinite"/><animate attributeName="y" values="7;1;6;2;7" dur="1.6s" repeatCount="indefinite"/></rect>
    <rect x="4" y="2" width="2" height="8" rx="1" fill="{w_color1}"><animate attributeName="height" values="8;3;9;4;8" dur="1.6s" repeatCount="indefinite"/><animate attributeName="y" values="2;7;1;6;2" dur="1.6s" repeatCount="indefinite"/></rect>
    <rect x="8" y="4" width="2" height="6" rx="1" fill="{w_color2}"><animate attributeName="height" values="5;9;3;7;5" dur="1.6s" repeatCount="indefinite"/><animate attributeName="y" values="5;1;7;3;5" dur="1.6s" repeatCount="indefinite"/></rect>
  </g>
  <text x="{left_x + left_w - 14}" y="248" text-anchor="end" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="9.5">sys · profile</text>

  <rect x="50" y="266" width="{left_w - 16}" height="33" rx="7" fill="{w_color0}" fill-opacity="0.08" stroke="{w_color0}" stroke-opacity="0.26" stroke-width="0.7">
    <animate attributeName="y" values="266;304;342;266" keyTimes="0;0.3333;0.6667;1" calcMode="spline" keySplines="0.4 0 0.2 1; 0.4 0 0.2 1; 0.4 0 0.2 1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="fill" values="{w_color0};{w_color1};{w_color2};{w_color0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="stroke" values="{w_color0};{w_color1};{w_color2};{w_color0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
  </rect>
  <rect x="52" y="270" width="2.6" height="25" rx="1.3" fill="{w_color0}" opacity="0.95">
    <animate attributeName="y" values="270;308;346;270" keyTimes="0;0.3333;0.6667;1" calcMode="spline" keySplines="0.4 0 0.2 1; 0.4 0 0.2 1; 0.4 0 0.2 1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="fill" values="{w_color0};{w_color1};{w_color2};{w_color0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
  </rect>

{chr(10).join(whoami_svg)}

  <!-- Codebase Footprint & Telemetry Card -->
  <rect x="{left_x}" y="{tel_y}" width="{left_w}" height="{tel_h}" rx="11" fill="{t.card_bg}" fill-opacity="{t.card_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"{ds_attr}/>
  <line x1="{left_x + 14}" y1="{tel_y + 0.8}" x2="{left_x + left_w - 14}" y2="{tel_y + 0.8}" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.75" stroke-linecap="round"/>

  <text x="58" y="423" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.8">CODEBASE FOOTPRINT</text>
  <text x="{left_x + left_w - 16}" y="423" text-anchor="end" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="9.5" font-weight="600">{mb_str} · {stats["language_count"]} LANGS</text>

  <g clip-path="url(#bar_clip)">
    {"".join(segs_svg)}
    <rect x="-120" y="{bar_y:.1f}" width="110" height="{bar_h:.1f}" fill="url(#badge_glint)">
      <animate attributeName="x" values="-120;{bar_x + bar_w + 40:.1f}" dur="3.8s" repeatCount="indefinite"/>
    </rect>
  </g>
  {"".join(legend_svg)}
  <line x1="58" y1="490" x2="{left_x + left_w - 16}" y2="490" stroke="{t.border}" stroke-opacity="0.08" stroke-width="0.7"/>
  {"".join(tel_rows_svg)}

  <!-- Vertical Separator -->
  <line x1="433" y1="72" x2="433" y2="{content_bottom}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.75"/>

  <!-- ═══ RIGHT PANE: HIGH-SIGNAL PROJECTS, FIRMWARE & CORE STACK ═══ -->
{chr(10).join(cards_svg)}
</g>

<!-- Floating Ambient Micro-Particles -->
<g clip-path="url(#mc)">
  <circle cx="110" cy="565" r="1.1" fill="{ag0}" opacity="0"><animate attributeName="cy" values="565;430;565" dur="13s" repeatCount="indefinite"/><animate attributeName="cx" values="110;122;110" dur="13s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.30;0.30;0" keyTimes="0;0.15;0.82;1" dur="13s" repeatCount="indefinite"/></circle>
  <circle cx="380" cy="540" r="0.9" fill="{ag1}" opacity="0"><animate attributeName="cy" values="540;380;540" dur="11s" repeatCount="indefinite"/><animate attributeName="cx" values="380;368;380" dur="11s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.26;0.26;0" keyTimes="0;0.15;0.8;1" dur="11s" repeatCount="indefinite"/></circle>
  <circle cx="720" cy="575" r="1.2" fill="{ag2}" opacity="0"><animate attributeName="cy" values="575;445;575" dur="15s" repeatCount="indefinite"/><animate attributeName="cx" values="720;736;720" dur="15s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.22;0.22;0" keyTimes="0;0.12;0.85;1" dur="15s" repeatCount="indefinite"/></circle>
  <circle cx="1090" cy="220" r="1.0" fill="{ag3}" opacity="0"><animate attributeName="cy" values="220;125;220" dur="12s" repeatCount="indefinite"/><animate attributeName="cx" values="1090;1078;1090" dur="12s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.24;0.24;0" keyTimes="0;0.15;0.82;1" dur="12s" repeatCount="indefinite"/></circle>
</g>

<!-- Outer Shimmer Border, Glass Sheen & Scanline -->
<rect x="0" y="0" width="{W}" height="{H}" rx="18" fill="none" stroke="url(#bs)" stroke-width="1.4"/>
<rect x="0" y="0" width="{W}" height="180" rx="18" fill="url(#gl)" clip-path="url(#mc)"/>
<rect x="0" y="0" width="{W}" height="1" fill="{t.scan_color}" fill-opacity="{t.scan_op}" clip-path="url(#mc)">
  <animate attributeName="y" from="0" to="{H}" dur="5.2s" repeatCount="indefinite"/>
</rect>
</svg>
'''


def build_button_svg(btn: dict[str, str], widths: dict[str, float]) -> str:
    """Render a symmetric, dual-theme glass social action button SVG with hover feedback."""
    label = btn["label"]
    tw = widths[f"btn:{label}"]
    pad_l, icon_w, gap, pad_r = 16.0, 16.0, 9.0, 16.0
    rect_w = round(pad_l + icon_w + gap + tw + pad_r, 1)
    svg_w = round(rect_w + 4.0, 1)
    svg_h, rect_h = 46, 40
    text_x = pad_l + icon_w + gap + 2.0

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w:.0f} {svg_h}" width="{svg_w:.0f}" height="{svg_h}">
  <title>{html.escape(btn["title"])}</title>
  <defs>
    <linearGradient id="bg_dark" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#162036"/>
      <stop offset="100%" stop-color="#0B1222"/>
    </linearGradient>
    <linearGradient id="bg_light" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#F1F5F9"/>
    </linearGradient>
  </defs>
  <style>
    .btn {{ cursor: pointer; transition: transform 0.2s ease; }}
    .btn:hover {{ transform: translateY(-1.5px); }}
    .bg {{ fill: url(#bg_dark); stroke: rgba(255,255,255,0.11); transition: stroke 0.2s ease, stroke-width 0.2s ease; }}
    .btn:hover .bg {{ stroke: rgba(56,189,248,0.72); stroke-width: 1.25; }}
    .hl {{ stroke: rgba(255,255,255,0.12); }}
    .text {{ fill: #F8FAFC; font-family: {FONT_SANS}; font-size: 13.5px; font-weight: 600; transition: fill 0.2s ease; }}
    .btn:hover .text {{ fill: #38BDF8; }}
    .icon {{ fill: #94A3B8; color: #94A3B8; transition: fill 0.2s ease, color 0.2s ease; }}
    .btn:hover .icon {{ fill: #38BDF8; color: #38BDF8; }}
    @media (prefers-color-scheme: light) {{
      .bg {{ fill: url(#bg_light); stroke: rgba(15,23,42,0.10); filter: drop-shadow(0px 1.5px 3px rgba(15,23,42,0.07)); }}
      .btn:hover .bg {{ stroke: rgba(2,132,199,0.72); }}
      .hl {{ stroke: rgba(255,255,255,0.9); }}
      .text {{ fill: #0F172A; }}
      .btn:hover .text {{ fill: #0284C7; }}
      .icon {{ fill: #475569; color: #475569; }}
      .btn:hover .icon {{ fill: #0284C7; color: #0284C7; }}
    }}
  </style>
  <g class="btn">
    <rect x="2" y="2" width="{rect_w:.1f}" height="{rect_h}" rx="11.5" class="bg" stroke-width="1"/>
    <line x1="14" y1="2.9" x2="{rect_w - 10:.1f}" y2="2.9" class="hl" stroke-width="0.8" stroke-linecap="round"/>
    <g class="icon" transform="translate({pad_l + 2:.1f}, 14)">
      {btn["icon"]}
    </g>
    <text x="{text_x:.1f}" y="26.8" class="text">{html.escape(label)}</text>
  </g>
</svg>
'''


def build_profile_json(stats: dict[str, Any]) -> dict[str, Any]:
    """Export unified JSON payload consumed by the cursor-reactive interactive UI."""
    repo_meta = stats.get("repo_meta", {})

    def enrich(name: str, repo_key: str, lang: str, desc: str, url: str, cat: str) -> dict[str, Any]:
        meta = repo_meta.get(repo_key, {})
        return {
            "name": name,
            "repo": repo_key,
            "lang": lang,
            "desc": desc,
            "full_desc": meta.get("full_desc") or desc,
            "stars": meta.get("stars", 0),
            "kb": meta.get("kb", 0),
            "pushed_at": meta.get("pushed_at", ""),
            "url": url,
            "category": cat,
        }

    clean_stats = {k: v for k, v in stats.items() if k != "repo_meta"}
    return {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "identity": {
            "name": "Vikalp Sharma",
            "handle": "vikalp@smxf: ~",
            "org": "Vikalp-SMXF (SMXF)",
            "role": "Researcher at CloudTale",
            "mail": "m4xcyan@gmail.com",
            "eyebrow": "SYSTEMS · CRYPTO · DSP · AI · MCU",
            "focus": "Systems · PQC · Audio DSP · AI · MCU",
        },
        "stats": clean_stats,
        "ticker": FOCUS_TICKER,
        "whoami": [
            {"title": t, "sub": s, "dark": d, "light": l, "category": c}
            for t, s, d, l, c in WHOAMI_ROWS
        ],
        "projects": [
            enrich(n, u.rstrip("/").split("/")[-1], la, ds, u, "systems")
            for n, la, ds, u in SYSTEM_PROJECTS
        ]
        + [
            enrich(n, u.rstrip("/").split("/")[-1], la, ds, u, "ai")
            for n, la, ds, u in AI_PROJECTS
        ]
        + [
            enrich(n, u.rstrip("/").split("/")[-1], "C++ / MCU", ds, u, "embedded")
            for n, ds, u in EMBEDDED_MODULES
        ],
        "skills": CORE_SKILLS,
        "links": [
            {"label": b["label"], "href": b["href"], "title": b["title"]}
            for b in BUTTONS
            if b["file"] != "btn-live.svg"
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate profile SVG and JSON assets.")
    parser.add_argument("--fetch-github", action="store_true", help="Pull live stats from GitHub API")
    args = parser.parse_args()

    stats = DEFAULT_STATS
    if args.fetch_github:
        try:
            stats = fetch_github_stats()
            print(f"Fetched live GitHub stats: {stats['repo_count']} repos, {stats['total_bytes']} bytes.")
        except Exception as exc:
            print(f"[warn] GitHub API fetch failed, using cached baseline ({exc})")

    mb_str = f"{stats['total_bytes'] / 1_000_000:.2f} MB"
    measure_items: list[dict[str, Any]] = [
        {"key": "role", "text": "Researcher at CloudTale", "font_family": FONT_SANS, "font_size": "11.8", "font_weight": "600"},
        {"key": "badge_repos", "text": f"{stats['repo_count']} REPOS · {mb_str}", "font_family": FONT_MONO, "font_size": "10", "font_weight": "600"},
        {"key": "badge_skills", "text": f"50 SKILLS · {stats['language_count']} LANGS", "font_family": FONT_MONO, "font_size": "10", "font_weight": "600"},
    ]
    for tag in ["Rust · C · Wayland", "Python · GDScript · HTML", "RP2040 · ESP32 · AVR", "50 Verified Skills"]:
        measure_items.append({"key": f"ctag:{tag}", "text": tag, "font_family": FONT_MONO, "font_size": "9.8", "font_weight": "600"})
    for _, lang, _, _ in SYSTEM_PROJECTS + AI_PROJECTS:
        measure_items.append({"key": f"plang:{lang}", "text": lang, "font_family": FONT_MONO, "font_size": "8.8", "font_weight": "600"})
    for sk in CORE_SKILLS:
        measure_items.append({"key": f"cskill:{sk}", "text": sk, "font_family": FONT_SANS, "font_size": "10.8", "font_weight": "500"})
    for b in BUTTONS:
        measure_items.append({"key": f"btn:{b['label']}", "text": b["label"], "font_family": FONT_SANS, "font_size": "13.5", "font_weight": "600"})

    widths = measure_text_widths(measure_items)
    print(f"Measured {len(widths)} text items.")

    (ROOT / "dark.svg").write_text(build_hero_svg(DARK, widths, stats), encoding="utf-8")
    (ROOT / "light.svg").write_text(build_hero_svg(LIGHT, widths, stats), encoding="utf-8")

    for btn in BUTTONS:
        (ROOT / btn["file"]).write_text(build_button_svg(btn, widths), encoding="utf-8")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "profile.json").write_text(
        json.dumps(build_profile_json(stats), indent=2) + "\n", encoding="utf-8"
    )
    print("Generated dark.svg, light.svg, 5 buttons, and data/profile.json.")


if __name__ == "__main__":
    main()

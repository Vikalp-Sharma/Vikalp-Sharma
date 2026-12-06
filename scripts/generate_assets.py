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
    "repo_count": 21,
    "total_bytes": 2825233,
    "language_count": 12,
    "languages": [
        {"name": "Python", "short": "Py", "pct": 40.4, "dark": "#38BDF8", "light": "#0284C7"},
        {"name": "HTML/UI", "short": "HTML", "pct": 24.3, "dark": "#F472B6", "light": "#DB2777"},
        {"name": "Rust", "short": "Rust", "pct": 17.4, "dark": "#FB923C", "light": "#EA580C"},
        {"name": "GDScript", "short": "GD", "pct": 5.2, "dark": "#A78BFA", "light": "#6D28D9"},
        {"name": "C/C++/GLSL", "short": "C/C++", "pct": 6.4, "dark": "#34D399", "light": "#059669"},
        {"name": "Shell/Java/Bat", "short": "Other", "pct": 6.4, "dark": "#94A3B8", "light": "#64748B"},
    ],
}

FOCUS_TICKER = [
    "Systems · Zero-Unsafe & Low Latency",
    "Acoustics · Adaptive ANC & Spatial DSP",
    "Applied AI · Local Inference & Agents",
    "Silicon · Sensors, Buses & Tactile UI",
]

WHOAMI_ROWS = [
    (
        "Systems-First Builder",
        "Memory safety, zero-bloat & offline execution",
        "#38BDF8",
        "#0284C7",
        "systems",
    ),
    (
        "Applied R&D & Toolmaker",
        "Research-grade prototyping across AI & web",
        "#818CF8",
        "#4F46E5",
        "ai",
    ),
    (
        "Cross-Disciplinary Explorer",
        "Minimalist UX bridging physical hardware & 3D",
        "#34D399",
        "#059669",
        "robotics",
    ),
]

SKILL_DOMAINS = [
    (
        "Systems & Cryptography",
        "Security",
        "Post-quantum ratchets, Wayland daemons & tuning",
    ),
    (
        "Real-Time Audio & Graphics",
        "DSP · GPU",
        "Wiener ANC, neural audio & custom visualizers",
    ),
    (
        "AI, Automation & Voice",
        "R&D · QA",
        "Local inference, semantic CDP & Alexa skills",
    ),
    (
        "Robotics & Interactive 3D",
        "HRI · Sim",
        "Robot control, surgical/welding bots & 3D math",
    ),
]

SKILL_CAPABILITIES = [
    {
        "title": "Memory-Safe Systems",
        "badge": "Rust / C",
        "desc": "Zero-unsafe systems engineering, Wayland daemons & low-overhead OS tooling.",
        "detail": "Architects memory-safe native runtimes, Linux Wayland layer-shell compositing services, and cross-platform performance optimizers across Windows and Fedora/Arch/Debian.",
        "category": "systems",
        "tags": ["Rust", "C / C++", "Wayland", "Debugging"],
    },
    {
        "title": "Post-Quantum Security",
        "badge": "Crypto",
        "desc": "Multi-layer keychains, forward ratchets & verification test harnesses.",
        "detail": "Designs hybrid orthogonal post-quantum key exchange and continuous ratcheting primitives built without unsafe memory blocks and backed by security benchmarks.",
        "category": "systems",
        "tags": ["Post-Quantum Crypto", "Rust", "Technical Research"],
    },
    {
        "title": "Real-Time Audio DSP",
        "badge": "Audio",
        "desc": "Zero-alloc signal pipelines, 6-band Wiener ANC & neural audio enhancement.",
        "detail": "Builds low-latency audio graphs featuring multiband adaptive noise cancellation, MFCC acoustic feature extraction, and neural spatial processing.",
        "category": "systems",
        "tags": ["Real-Time DSP", "Rust", "Python"],
    },
    {
        "title": "Graphics & OS Tuning",
        "badge": "OpenGL",
        "desc": "GLSL shaders, desktop compositors & non-destructive latency tuning.",
        "detail": "Develops GPU-accelerated visualizers, custom desktop shells, and safe kernel/network/scheduler optimization workflows keeping OS security intact.",
        "category": "systems",
        "tags": ["GLSL / OpenGL", "Wayland", "C / C++"],
    },
    {
        "title": "AI & Prompt Engineering",
        "badge": "LLM / R&D",
        "desc": "CloudTale R&D, local 70B+ inference, structured prompts & model evals.",
        "detail": "Conducts applied AI research at CloudTale, engineering deterministic prompt pipelines, offline local model orchestration, and multi-step agent reasoning workflows.",
        "category": "ai",
        "tags": ["Artificial Intelligence (AI)", "Prompt Engineering", "Technical Research"],
    },
    {
        "title": "Automation & Test Tooling",
        "badge": "FastMCP",
        "desc": "Semantic DOM control, Chrome DevTools Protocol & automated QA runners.",
        "detail": "Builds programmatic browser, storage, network, and desktop automation suites with structured tool schemas and automated test verification harnesses.",
        "category": "ai",
        "tags": ["FastMCP / CDP", "Automation", "Test Automation Tools"],
    },
    {
        "title": "ML, Voice & Vision",
        "badge": "Scikit / ASK",
        "desc": "Scikit-Learn, Pandas, OpenCV vision, TF-IDF NLP & Alexa Skills Kit.",
        "detail": "Trains lightweight tabular, speech (MFCC), and computer-vision classifiers alongside voice interaction skills via Alexa Skills Kit (ASK).",
        "category": "ai",
        "tags": ["Scikit-Learn", "Pandas", "Alexa Skills Kit (ASK)", "Python"],
    },
    {
        "title": "Full-Stack & Mobile UI",
        "badge": "Web · UX",
        "desc": "Python Flask backends, Tkinter desktop apps & responsive UI/mobile systems.",
        "detail": "Designs high-craft interactive interfaces, Flask REST services, desktop utilities, and responsive multi-screen layouts calibrated for both dark and light themes.",
        "category": "ai",
        "tags": ["Full-Stack Dev", "Back-End Web", "Flask", "UI / Mobile Design", "Tkinter"],
    },
    {
        "title": "ROS & Robot Control",
        "badge": "Robotics",
        "desc": "Kinematics, autonomy & telemetry",
        "detail": "Implements ROS nodes, closed-loop robot control pipelines, and sensor-fusion telemetry across physical and simulated robotic platforms.",
        "category": "robotics",
        "tags": ["ROS", "Robotics", "Robot Control"],
    },
    {
        "title": "HRI & Specialized Bots",
        "badge": "Applied",
        "desc": "HRI, surgical & welding",
        "detail": "Explores safe human-robot interaction patterns alongside specialized industrial concepts including robotic welding and precision surgical actuation.",
        "category": "robotics",
        "tags": ["HRI", "Robotic Surgery", "Robotic Welding"],
    },
    {
        "title": "MCU & Edge Hardware",
        "badge": "RP2040 · ESP32",
        "desc": "Arduino, PIO RGB & sensor I/O",
        "detail": "Authors zero-dependency C++ firmware libraries for RP2040 hardware PIO state machines, ESP32 nodes, analog sticks, and real-time hardware alerts.",
        "category": "robotics",
        "tags": ["Arduino / IDE", "ESP32", "RP2040 PIO"],
    },
    {
        "title": "Serial Buses & Displays",
        "badge": "UART · I2C",
        "desc": "OLED, CDC & HID decks",
        "detail": "Engineers typed UART framing bridges, buffered SSD1306 I2C OLED renderers, and multi-gesture USB CDC/HID macropad firmware.",
        "category": "robotics",
        "tags": ["C / C++", "Esprit", "ESP"],
    },
    {
        "title": "Godot 4 & GDScript",
        "badge": "Game Dev",
        "desc": "3D engines, BSP & RL agents",
        "detail": "Builds real-time 3D worlds and pure-GDScript deep reinforcement learning environments inside Godot 4 with synced telemetry windows.",
        "category": "robotics",
        "tags": ["Godot 4", "GDScript", "Game Dev", "Game Programming"],
    },
    {
        "title": "Game Design & QA",
        "badge": "Mechanics",
        "desc": "Casual/mobile loops & testing",
        "detail": "Designs responsive gameplay mechanics, casual and mobile game loops, procedural aesthetics, and structured playtest QA workflows.",
        "category": "robotics",
        "tags": ["Game Design", "Mechanics & Art", "Mobile & Casual Games", "Game Testing"],
    },
]

CORE_SKILLS = [
    "Artificial Intelligence (AI)",
    "Prompt Engineering",
    "Technical Research",
    "Debugging",
    "Alexa Skills Kit (ASK)",
    "Automation",
    "Test Automation Tools",
    "Full-Stack Dev",
    "Back-End Web",
    "UI / Mobile Design",
    "Python",
    "Rust",
    "C / C++",
    "Flask",
    "Scikit-Learn",
    "Pandas",
    "Tkinter",
    "ROS",
    "Robotics",
    "Robot Control",
    "HRI",
    "Robotic Surgery",
    "Robotic Welding",
    "Arduino / IDE",
    "ESP32",
    "RP2040 PIO",
    "Post-Quantum Crypto",
    "Real-Time DSP",
    "Wayland / OpenGL",
    "FastMCP / CDP",
    "Godot 4",
    "GDScript",
    "Game Design",
    "Mechanics & Art",
    "Mobile & Casual Games",
    "Game Testing",
]

HERO_PILL_SKILLS = [
    "Prompt Engineering",
    "Full-Stack Dev",
    "Flask",
    "UI / Mobile UX",
    "Scikit-Learn",
    "Pandas",
    "ROS",
    "ESP32 / RP2040",
    "Godot 4",
    "OpenGL",
    "Tkinter",
    "Test Auto",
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
        "label": "Da-Ta",
        "title": "Launch Da-Ta Interactive Showcase",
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
            scale = 0.60 if "monospace" in item["font_family"] else 0.57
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
    """Render a minimal, spacious 1200x540 profile terminal SVG with real GitHub telemetry."""
    t = theme
    W, H = 1200, 540
    win_h = H - 40  # 500 -> y=20..520
    content_bottom = 496
    left_x, left_w = 52, 396
    cx, cw = 492, 656
    inner_pad = 20

    ds_attr = ' filter="url(#ds)"' if t.use_shadow else ""

    role_text = "Researcher at CloudTale"
    role_w = max(224.0, round(widths["role"] + 48.0, 1))
    role_x = float(left_x)
    role_text_x = role_x + 24.0 + (role_w - 24.0) / 2.0

    # Minimal 3-card right stack: 164 + 14 + 114 + 14 + 110 = 416px (y=80..496)
    card_specs = [
        {"y": 80,  "h": 164, "title": "Multidisciplinary Craft",     "tag": "4 Pillars",                       "icon": "shield", "dark": "#38BDF8", "light": "#0284C7", "begin": "0.0s", "slot": 0},
        {"y": 258, "h": 114, "title": "Codebase & Languages",        "tag": f"{stats['language_count']} Languages", "icon": "spark",  "dark": "#A78BFA", "light": "#6D28D9", "begin": "1.2s", "slot": 1},
        {"y": 386, "h": 110, "title": "Other Skills & Toolkit",      "tag": "50 Verified Skills",              "icon": "layers", "dark": "#34D399", "light": "#059669", "begin": "2.4s", "slot": 2},
    ]

    card_clips = []
    card_defs = []
    cards_svg = []

    def card_shell(idx: int, spec: dict[str, Any], body_svg: str) -> str:
        cy, ch = spec["y"], spec["h"]
        accent = spec["dark"] if t.name == "dark" else spec["light"]
        card_clips.append(
            f'<clipPath id="cc{idx}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="13"/></clipPath>'
        )
        card_defs.append(
            f'<linearGradient id="cbeam{idx}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{accent}" stop-opacity="0"/>'
            f'<stop offset="50%" stop-color="{accent}" stop-opacity="0.95"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
            f'</linearGradient>'
            f'<radialGradient id="cglow{idx}" cx="8%" cy="0%" r="55%">'
            f'<stop offset="0%" stop-color="{accent}" stop-opacity="{"0.11" if t.name == "dark" else "0.065"}"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        tag_text = spec["tag"]
        tag_w = round(widths[f"ctag:{tag_text}"] + 22.0, 1)
        tag_x = cx + cw - inner_pad - tag_w
        act_kt, act_vals = slot_keytimes(spec["slot"], 3)
        glow_vals = act_vals.replace("0.22", "0")
        icon_svg = render_domain_icon(spec["icon"], cx + inner_pad + 4, cy + 16.5, accent)

        return f'''  <g class="hover-card">
    <rect class="card-bg" x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="13" fill="{t.card_bg}" fill-opacity="{t.card_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.9"{ds_attr}/>
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="13" fill="url(#cglow{idx})" opacity="0" clip-path="url(#cc{idx})">
      <animate attributeName="opacity" values="{glow_vals}" keyTimes="{act_kt}" dur="12s" repeatCount="indefinite"/>
    </rect>
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="13" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1" opacity="0.22">
      <animate attributeName="opacity" values="{act_vals}" keyTimes="{act_kt}" dur="12s" repeatCount="indefinite"/>
    </rect>
    <line x1="{cx + 16}" y1="{cy + 0.8}" x2="{cx + cw - 16}" y2="{cy + 0.8}" stroke="{t.border}" stroke-opacity="{"0.08" if t.name == "dark" else "0.75"}" stroke-width="0.7" stroke-linecap="round"/>
    <line x1="{cx + 16}" y1="{cy + 0.8}" x2="{cx + 188}" y2="{cy + 0.8}" stroke="{accent}" stroke-opacity="0.82" stroke-width="1.8" stroke-linecap="round"/>
    <rect x="260" y="{cy}" width="210" height="1.8" fill="url(#cbeam{idx})" clip-path="url(#cc{idx})">
      <animate attributeName="x" values="260;1220" begin="{spec["begin"]}" dur="5.0s" repeatCount="indefinite"/>
    </rect>
    <rect x="{cx + inner_pad}" y="{cy + 12.5}" width="20" height="20" rx="6" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.34" stroke-width="0.65"/>
    {icon_svg}
    <text x="{cx + inner_pad + 28}" y="{cy + 26.5}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="13.2" font-weight="700">{html.escape(spec["title"])}</text>
    <circle cx="{tag_x - 11:.1f}" cy="{cy + 22.5}" r="3" fill="{accent}">
      <animate attributeName="opacity" values="{act_vals}" keyTimes="{act_kt}" dur="12s" repeatCount="indefinite"/>
    </circle>
    <rect x="{tag_x:.1f}" y="{cy + 13.5}" width="{tag_w:.1f}" height="18" rx="9" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.34" stroke-width="0.65"/>
    <text x="{tag_x + tag_w / 2:.1f}" y="{cy + 25.8}" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="9.8" font-weight="600">{html.escape(tag_text)}</text>
    {body_svg}
  </g>'''

    # Card 1: 4 spacious multidisciplinary skill domain tiles in a 2x2 grid
    tile_gap = 12.0
    tile_w = (cw - 2 * inner_pad - tile_gap) / 2.0  # 302px
    tile_h = 47.0
    sys_accent = "#38BDF8" if t.name == "dark" else "#0284C7"
    skill_tiles_svg = []
    for idx, (name, badge, desc) in enumerate(SKILL_DOMAINS):
        col, row = idx % 2, idx // 2
        tx = cx + inner_pad + col * (tile_w + tile_gap)
        ty = 124.0 + row * (tile_h + 10.0)
        lw = round(widths[f"plang:{badge}"] + 16.0, 1)
        lx = tx + tile_w - 11.0 - lw
        skill_tiles_svg.append(
            f'<g class="hover-tile">'
            f'<rect x="{tx + 1:.1f}" y="{ty + 2.5:.1f}" width="{tile_w:.1f}" height="{tile_h:.1f}" rx="9.5" fill="#000000" fill-opacity="{"0.26" if t.name == "dark" else "0.05"}"/>'
            f'<rect class="tile-bg" x="{tx:.1f}" y="{ty:.1f}" width="{tile_w:.1f}" height="{tile_h:.1f}" rx="9.5" fill="{t.tile_bg}" fill-opacity="{t.tile_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.7"/>'
            f'<line x1="{tx + 12:.1f}" y1="{ty + 0.7:.1f}" x2="{tx + tile_w - 12:.1f}" y2="{ty + 0.7:.1f}" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.6" stroke-linecap="round"/>'
            f'<text x="{tx + 13:.1f}" y="{ty + 19.5:.1f}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="12.2" font-weight="700">{html.escape(name)}</text>'
            f'<rect x="{lx:.1f}" y="{ty + 7.5:.1f}" width="{lw:.1f}" height="16" rx="8" fill="{sys_accent}" fill-opacity="0.13" stroke="{sys_accent}" stroke-opacity="0.32" stroke-width="0.6"/>'
            f'<text x="{lx + lw / 2:.1f}" y="{ty + 18.4:.1f}" text-anchor="middle" fill="{sys_accent}" font-family="{FONT_MONO}" font-size="9.2" font-weight="600">{html.escape(badge)}</text>'
            f'<text x="{tx + 13:.1f}" y="{ty + 36.5:.1f}" fill="{t.text_lo}" font-family="{FONT_SANS}" font-size="10.4" font-weight="500">{html.escape(desc)}</text>'
            f'</g>'
        )
    cards_svg.append(card_shell(1, card_specs[0], "".join(skill_tiles_svg)))

    # Card 2: Spacious single-row Language Footprint Bar + top 5 chips
    bar_x, bar_y, bar_w, bar_h = float(cx + inner_pad), 308.0, float(cw - 2 * inner_pad), 10.0
    segs_svg = []
    sx = bar_x
    for idx, lang in enumerate(stats["languages"]):
        sw = round(bar_w * lang["pct"] / 100.0, 1)
        if idx == len(stats["languages"]) - 1:
            sw = round(bar_x + bar_w - sx, 1)
        col = lang["dark"] if t.name == "dark" else lang["light"]
        segs_svg.append(f'<rect x="{sx:.1f}" y="{bar_y:.1f}" width="{max(3.0, sw):.1f}" height="{bar_h:.1f}" fill="{col}"/>')
        sx += sw

    top_langs = stats["languages"][:5]
    legend_svg = []
    col_step = bar_w / 5.0
    for idx, lang in enumerate(top_langs):
        lx = bar_x + idx * col_step
        ly = 345.0
        col = lang["dark"] if t.name == "dark" else lang["light"]
        legend_svg.append(
            f'<circle cx="{lx + 4:.1f}" cy="{ly - 3.8:.1f}" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 13:.1f}" y="{ly:.1f}" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="10.8" font-weight="600">{lang["short"]} {lang["pct"]:.1f}%</text>'
        )
    card2_body = (
        f'<g clip-path="url(#bar_clip)">{"".join(segs_svg)}'
        f'<rect x="{cx - 120}" y="{bar_y:.1f}" width="120" height="{bar_h:.1f}" fill="url(#badge_glint)">'
        f'<animate attributeName="x" values="{cx - 120};{bar_x + bar_w + 40:.1f}" dur="3.8s" repeatCount="indefinite"/></rect></g>'
        + "".join(legend_svg)
    )
    cards_svg.append(card_shell(2, card_specs[1], card2_body))

    # Card 3: Crisp, generously padded extended skill pills across 2 rows
    skill_rows = pack_pills(HERO_PILL_SKILLS, widths, "mskill", cw - 2 * inner_pad, pad_x=20.0, gap=8.0)
    assert len(skill_rows) <= 2, f"Minimal skills wrapped to {len(skill_rows)} rows"
    skill_out = []
    for r_idx, row in enumerate(skill_rows):
        px = float(cx + inner_pad)
        py = float(430 + r_idx * 32)
        for s_name, pw in row:
            skill_out.append(
                f'<g class="hover-pill">'
                f'<rect class="pill-bg" x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="24" rx="12" '
                f'fill="{t.pill_bg}" fill-opacity="{t.pill_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.75"/>'
                f'<text x="{px + pw / 2:.1f}" y="{py + 15.8:.1f}" text-anchor="middle" fill="{t.text_pill}" font-family="{FONT_SANS}" font-size="11.0" font-weight="500">{html.escape(s_name)}</text>'
                f'</g>'
            )
            px += pw + 8.0
    cards_svg.append(card_shell(3, card_specs[2], "".join(skill_out)))

    # Minimal 4-item vertical slot ticker (16s loop -> 4s per item)
    minimal_ticker = FOCUS_TICKER
    ticker_items = []
    counter_items = []
    n_items = len(minimal_ticker)
    slot_h = 28
    for i, item in enumerate(minimal_ticker):
        s = i / n_items
        enter = s + 0.03
        hold_end = s + 0.22
        exit_end = s + 0.25
        if i == 0:
            t_kt = f"0;{hold_end:.4f};{exit_end:.4f};0.9700;1"
            t_vals = f"0 0;0 0;0 -{slot_h};0 {slot_h};0 0"
            t_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1"
            o_kt = t_kt
            o_vals = "1;1;0;0;1"
            o_splines = t_splines
            c_kt, c_vals = f"0;{exit_end:.4f};1", "1;0;0"
            init_y, init_op = 0, 1
        else:
            t_kt = f"0;{s:.4f};{enter:.4f};{hold_end:.4f};{exit_end:.4f};1"
            t_vals = f"0 {slot_h};0 {slot_h};0 0;0 0;0 -{slot_h};0 {slot_h}"
            t_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1;0 0 1 1"
            o_kt, o_vals, o_splines = t_kt, "0;0;1;1;0;0", t_splines
            c_kt = f"0;{s:.4f};{exit_end:.4f};1" if i < n_items - 1 else f"0;{s:.4f};1"
            c_vals = "0;1;0;0" if i < n_items - 1 else "0;1;1"
            init_y, init_op = slot_h, 0

        ticker_items.append(
            f'''    <g opacity="{init_op}" transform="translate(0,{init_y})">
      <animateTransform attributeName="transform" type="translate" values="{t_vals}" keyTimes="{t_kt}" calcMode="spline" keySplines="{t_splines}" dur="16s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="{o_vals}" keyTimes="{o_kt}" calcMode="spline" keySplines="{o_splines}" dur="16s" repeatCount="indefinite"/>
      <text x="{left_x + 44}" y="227" fill="url(#ag)" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">{html.escape(item)}</text>
    </g>'''
        )
        counter_items.append(
            f'<text x="{left_x + left_w - 14}" y="226.5" text-anchor="end" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="9.8" opacity="{1 if i == 0 else 0}">0{i + 1}/0{n_items}'
            f'<animate attributeName="opacity" values="{c_vals}" keyTimes="{c_kt}" calcMode="discrete" dur="16s" repeatCount="indefinite"/>'
            f'</text>'
        )

    # Spacious $ whoami rows (44px pitch)
    whoami_svg = []
    for i, (title, sub, c_dark, c_light, _cat) in enumerate(WHOAMI_ROWS):
        ry = 315 + i * 44
        col = c_dark if t.name == "dark" else c_light
        if i == 0:
            w_kt, w_vals = "0;0.28;0.35;0.95;1", "1;1;0.28;0.28;1"
        elif i == 1:
            w_kt, w_vals = "0;0.31;0.36;0.62;0.68;1", "0.28;0.28;1;1;0.28;0.28"
        else:
            w_kt, w_vals = "0;0.64;0.70;0.96;1", "0.28;0.28;1;1;0.28"
        whoami_svg.append(
            f'  <g>\n'
            f'    <text x="{left_x + 22}" y="{ry}" fill="{col}" font-family="{FONT_MONO}" font-size="12" font-weight="700">&gt;'
            f'<animate attributeName="opacity" values="{w_vals}" keyTimes="{w_kt}" dur="9s" repeatCount="indefinite"/></text>\n'
            f'    <text x="{left_x + 38}" y="{ry}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="12.2" font-weight="600">{html.escape(title)}</text>\n'
            f'    <text x="{left_x + 38}" y="{ry + 16}" fill="{t.text_lo}" font-family="{FONT_SANS}" font-size="10.8">{html.escape(sub)}</text>\n'
            f'  </g>'
        )

    ag0, ag1, ag2, ag3 = t.ag_stops
    b0, b1 = t.beam
    ao0, ao1, ao2 = t.aurora_op
    w_c0 = WHOAMI_ROWS[0][2] if t.name == "dark" else WHOAMI_ROWS[0][3]
    w_c1 = WHOAMI_ROWS[1][2] if t.name == "dark" else WHOAMI_ROWS[1][3]
    w_c2 = WHOAMI_ROWS[2][2] if t.name == "dark" else WHOAMI_ROWS[2][3]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>Vikalp Sharma — Research, Systems, AI &amp; Robotics Profile</title>
<defs>
  <style>
    .hover-card, .hover-tile, .hover-pill {{ cursor: pointer; }}
    .hover-card .card-bg, .hover-tile .tile-bg, .hover-pill .pill-bg {{
      transition: fill-opacity 0.22s ease, stroke-opacity 0.22s ease, stroke 0.22s ease;
    }}
    .hover-card:hover .card-bg {{ fill-opacity: 0.96; stroke: {t.badge_fg}; stroke-opacity: 0.45; }}
    .hover-tile:hover .tile-bg {{ fill-opacity: 1; stroke: {t.badge_fg}; stroke-opacity: 0.72; }}
    .hover-pill:hover .pill-bg {{ fill-opacity: 1; stroke: {t.badge_fg}; stroke-opacity: 0.65; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; transition: none !important; }} }}
  </style>
  <linearGradient id="ag" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{ag0}"><animate attributeName="stop-color" values="{ag0};{ag1};{ag2};{ag3};{ag0}" dur="7s" repeatCount="indefinite"/></stop>
    <stop offset="50%" stop-color="{ag1}"><animate attributeName="stop-color" values="{ag1};{ag2};{ag3};{ag0};{ag1}" dur="7s" repeatCount="indefinite"/></stop>
    <stop offset="100%" stop-color="{ag2}"><animate attributeName="stop-color" values="{ag2};{ag3};{ag0};{ag1};{ag2}" dur="7s" repeatCount="indefinite"/></stop>
  </linearGradient>
  <linearGradient id="beam" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{b0}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{b0}" stop-opacity="0.95"/>
    <stop offset="100%" stop-color="{b1}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="gb" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#0EA5E9" stop-opacity="{ao0}"/><stop offset="100%" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>
  <radialGradient id="gp" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#7C3AED" stop-opacity="{ao1}"/><stop offset="100%" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
  <radialGradient id="ge" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#10B981" stop-opacity="{ao2}"/><stop offset="100%" stop-color="#10B981" stop-opacity="0"/></radialGradient>
  <pattern id="dotgrid" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="1.2" cy="1.2" r="0.8" fill="{t.grid_color}" fill-opacity="{t.grid_op}"/>
  </pattern>
  <radialGradient id="gridfade" cx="50%" cy="50%" r="60%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
    <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
  </radialGradient>
  <mask id="gridmask"><rect x="24" y="60" width="1152" height="{win_h - 40}" fill="url(#gridfade)"/></mask>
  <linearGradient id="bs" x1="-0.5" y1="0" x2="0.5" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <stop offset="40%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{t.shimmer}" stop-opacity="{t.shimmer_op}"/>
    <stop offset="60%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{t.shimmer}" stop-opacity="0"/>
    <animate attributeName="x1" values="-0.5;1.5" dur="4.2s" repeatCount="indefinite"/>
    <animate attributeName="x2" values="0.5;2.5" dur="4.2s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="badge_glint" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
    <stop offset="50%" stop-color="#FFFFFF" stop-opacity="{"0.28" if t.name == "dark" else "0.55"}"/>
    <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FFFFFF" stop-opacity="{t.sheen_op}"/><stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
  <filter id="nf" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n"/></filter>
  <filter id="glow" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3.5"/></filter>
  {"<filter id=\"ds\" x=\"-3%\" y=\"-3%\" width=\"106%\" height=\"108%\"><feDropShadow dx=\"0\" dy=\"2\" stdDeviation=\"4\" flood-color=\"#0F172A\" flood-opacity=\"0.055\"/></filter>" if t.use_shadow else ""}
  <clipPath id="mc"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  <clipPath id="badge_clip"><rect x="{role_x:.1f}" y="160" width="{role_w:.1f}" height="28" rx="14"/></clipPath>
  <clipPath id="ticker_clip"><rect x="{left_x + 42}" y="209" width="294" height="{slot_h}"/></clipPath>
  <clipPath id="prompt_clip"><rect x="{left_x}" y="206" width="{left_w}" height="34" rx="9"/></clipPath>
  <clipPath id="bar_clip"><rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5"/></clipPath>
  {"".join(card_clips)}
  {"".join(card_defs)}
</defs>

<rect width="{W}" height="{H}" rx="20" fill="{t.canvas}"/>
<g clip-path="url(#mc)">
  <ellipse cx="220" cy="140" rx="340" ry="220" fill="url(#gb)">
    <animate attributeName="cx" values="200;310;240;200" dur="18s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="130;190;110;130" dur="14s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="960" cy="190" rx="320" ry="230" fill="url(#gp)">
    <animate attributeName="cx" values="980;860;950;980" dur="21s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="180;255;160;180" dur="17s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="660" cy="450" rx="300" ry="180" fill="url(#ge)">
    <animate attributeName="cx" values="620;740;660;620" dur="16s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="460;390;470;460" dur="19s" repeatCount="indefinite"/>
  </ellipse>
</g>
<rect width="{W}" height="{H}" rx="20" filter="url(#nf)" opacity="{t.noise_op}" clip-path="url(#mc)"/>

<g clip-path="url(#mc)">
  <rect x="24" y="20" width="1152" height="{win_h}" rx="16" fill="{t.win_bg}" fill-opacity="{t.win_op}"{ds_attr}/>
  <rect x="24" y="60" width="1152" height="{win_h - 40}" fill="url(#dotgrid)" mask="url(#gridmask)"/>
  <rect x="24" y="20" width="1152" height="{win_h}" rx="16" fill="none" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.9"/>
  <line x1="42" y1="20.8" x2="1158" y2="20.8" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.8" stroke-linecap="round"/>

  <!-- Window Titlebar -->
  <rect x="24" y="20" width="1152" height="40" rx="16" fill="{t.title_bg}" fill-opacity="{t.title_op}"/>
  <rect x="24" y="44" width="1152" height="16" fill="{t.title_bg}" fill-opacity="{t.title_op}"/>
  <line x1="24" y1="60" x2="1176" y2="60" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>

  <rect x="-220" y="59.1" width="220" height="1.8" fill="url(#beam)" clip-path="url(#mc)">
    <animate attributeName="x" values="-220;1220" dur="4.8s" repeatCount="indefinite"/>
  </rect>

  <circle cx="50" cy="40" r="5.2" fill="#FF5F57" fill-opacity="0.92"/><circle cx="69" cy="40" r="5.2" fill="#FEBC2E" fill-opacity="0.92"/><circle cx="88" cy="40" r="5.2" fill="#28C840" fill-opacity="0.92"/>
  <text x="600" y="44" text-anchor="middle" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="12" font-weight="600">vikalp@smxf: ~</text>

  <!-- ═══ LEFT COLUMN: SPACIOUS IDENTITY + $ whoami ═══ -->
  <g transform="translate({left_x}, 82)">
    <rect x="0" y="0" width="17" height="17" rx="4.8" fill="{t.badge_bg}" fill-opacity="0.16" stroke="{t.badge_stroke}" stroke-opacity="0.42" stroke-width="0.8"/>
    <path d="M4.8 5.5 L7.8 8.5 L4.8 11.5 M8.8 11.5 H12.2" fill="none" stroke="{t.badge_fg}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <text x="{left_x + 25}" y="94.5" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2">RESEARCH · SYSTEMS · AI · ROBOTICS</text>
  <text x="{left_x}" y="133" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="31" font-weight="700" letter-spacing="-0.4">I'm Vikalp Sharma</text>
  <rect x="{left_x}" y="143" width="268" height="3.2" rx="1.6" fill="url(#ag)" opacity="{"0.55" if t.name == "dark" else "0.22"}" filter="url(#glow)"/>
  <rect x="{left_x}" y="143" width="268" height="2.6" rx="1.3" fill="url(#ag)" opacity="0.96"/>

  <!-- Blue Role Pill (ONLY place mentioning Researcher at CloudTale) -->
  <rect x="{role_x:.1f}" y="160" width="{role_w:.1f}" height="28" rx="14" fill="{t.badge_bg}" fill-opacity="0.14" stroke="{t.badge_stroke}" stroke-opacity="0.50" stroke-width="0.95"/>
  <circle cx="{role_x + 17:.1f}" cy="174" r="3.2" fill="{t.badge_fg}"/>
  <circle cx="{role_x + 17:.1f}" cy="174" r="3.2" fill="none" stroke="{t.badge_fg}" stroke-width="1" opacity="0">
    <animate attributeName="r" values="3.2;9" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.72;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="{role_text_x:.1f}" y="178" text-anchor="middle" fill="{t.badge_fg}" font-family="{FONT_SANS}" font-size="12.0" font-weight="600">{role_text}</text>
  <rect x="-80" y="160" width="64" height="28" fill="url(#badge_glint)" clip-path="url(#badge_clip)">
    <animate attributeName="x" values="-80;320;320" keyTimes="0;0.42;1" dur="4.8s" repeatCount="indefinite"/>
  </rect>

  <!-- Minimal Rotating Focus Prompt -->
  <rect x="{left_x}" y="206" width="{left_w}" height="34" rx="9" fill="{t.inset_bg}" fill-opacity="{t.inset_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.8"/>
  <text x="{left_x + 13}" y="227" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="12.2" font-weight="700">&gt;_</text>
  <rect x="{left_x + 34}" y="216.5" width="2.5" height="13" rx="1" fill="{t.cursor}">
    <animate attributeName="opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
  <g clip-path="url(#ticker_clip)">
{chr(10).join(ticker_items)}
  </g>
  {"".join(counter_items)}
  <rect x="{left_x}" y="238.2" width="0" height="1.8" fill="url(#ag)" opacity="0.85" clip-path="url(#prompt_clip)">
    <animate attributeName="width" values="0;{left_w}" dur="4s" repeatCount="indefinite"/>
  </rect>

  <!-- Spacious $ whoami + Contact Footer Card (y=256..496, h=240) -->
  <rect x="{left_x}" y="256" width="{left_w}" height="240" rx="13" fill="{t.inset_bg}" fill-opacity="{t.inset_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.9"{ds_attr}/>
  <line x1="{left_x + 16}" y1="256.8" x2="{left_x + left_w - 16}" y2="256.8" stroke="#FFFFFF" stroke-opacity="{t.specular_op}" stroke-width="0.75" stroke-linecap="round"/>
  <line x1="{left_x}" y1="288" x2="{left_x + left_w}" y2="288" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <text x="{left_x + 16}" y="276" fill="{t.badge_fg}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">$ whoami</text>
  <rect x="{left_x + 80}" y="266.5" width="6.5" height="11.5" rx="1" fill="{t.cursor}">
    <animate attributeName="opacity" values="0.9;0.1;0.9" dur="1.05s" repeatCount="indefinite"/>
  </rect>
  <g transform="translate({left_x + left_w - 112}, 267)">
    <rect x="0" y="5" width="2" height="5" rx="1" fill="{w_c0}"><animate attributeName="height" values="3;9;4;8;3" dur="1.6s" repeatCount="indefinite"/><animate attributeName="y" values="7;1;6;2;7" dur="1.6s" repeatCount="indefinite"/></rect>
    <rect x="4" y="2" width="2" height="8" rx="1" fill="{w_c1}"><animate attributeName="height" values="8;3;9;4;8" dur="1.6s" repeatCount="indefinite"/><animate attributeName="y" values="2;7;1;6;2" dur="1.6s" repeatCount="indefinite"/></rect>
    <rect x="8" y="4" width="2" height="6" rx="1" fill="{w_c2}"><animate attributeName="height" values="5;9;3;7;5" dur="1.6s" repeatCount="indefinite"/><animate attributeName="y" values="5;1;7;3;5" dur="1.6s" repeatCount="indefinite"/></rect>
  </g>
  <text x="{left_x + left_w - 16}" y="276" text-anchor="end" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="9.8">sys · profile</text>

  <rect x="{left_x + 10}" y="299" width="{left_w - 20}" height="38" rx="8" fill="{w_c0}" fill-opacity="0.08" stroke="{w_c0}" stroke-opacity="0.28" stroke-width="0.75">
    <animate attributeName="y" values="299;343;387;299" keyTimes="0;0.3333;0.6667;1" calcMode="spline" keySplines="0.4 0 0.2 1; 0.4 0 0.2 1; 0.4 0 0.2 1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="fill" values="{w_c0};{w_c1};{w_c2};{w_c0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="stroke" values="{w_c0};{w_c1};{w_c2};{w_c0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
  </rect>
  <rect x="{left_x + 12}" y="304" width="2.8" height="28" rx="1.4" fill="{w_c0}" opacity="0.95">
    <animate attributeName="y" values="304;348;392;304" keyTimes="0;0.3333;0.6667;1" calcMode="spline" keySplines="0.4 0 0.2 1; 0.4 0 0.2 1; 0.4 0 0.2 1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="fill" values="{w_c0};{w_c1};{w_c2};{w_c0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
  </rect>

{chr(10).join(whoami_svg)}

  <line x1="{left_x + 16}" y1="444" x2="{left_x + left_w - 16}" y2="444" stroke="{t.border}" stroke-opacity="0.08" stroke-width="0.7"/>
  <text x="{left_x + 16}" y="473" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="11">-&gt; org</text>
  <text x="{left_x + 70}" y="473" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600">Vikalp-SMXF</text>
  <text x="{left_x + left_w - 16}" y="473" text-anchor="end" fill="{t.badge_fg}" font-family="{FONT_MONO}" font-size="11.2" font-weight="600">m4xcyan@gmail.com</text>

  <!-- Vertical Separator -->
  <line x1="470" y1="80" x2="470" y2="{content_bottom}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.75"/>

  <!-- ═══ RIGHT PANE: MINIMAL 3-CARD STACK ═══ -->
{chr(10).join(cards_svg)}
</g>

<!-- Floating Ambient Micro-Particles -->
<g clip-path="url(#mc)">
  <circle cx="110" cy="480" r="1.1" fill="{ag0}" opacity="0"><animate attributeName="cy" values="480;360;480" dur="13s" repeatCount="indefinite"/><animate attributeName="cx" values="110;122;110" dur="13s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.30;0.30;0" keyTimes="0;0.15;0.82;1" dur="13s" repeatCount="indefinite"/></circle>
  <circle cx="465" cy="460" r="0.9" fill="{ag1}" opacity="0"><animate attributeName="cy" values="460;320;460" dur="11s" repeatCount="indefinite"/><animate attributeName="cx" values="465;455;465" dur="11s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.26;0.26;0" keyTimes="0;0.15;0.8;1" dur="11s" repeatCount="indefinite"/></circle>
  <circle cx="1090" cy="210" r="1.0" fill="{ag3}" opacity="0"><animate attributeName="cy" values="210;115;210" dur="12s" repeatCount="indefinite"/><animate attributeName="cx" values="1090;1078;1090" dur="12s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.24;0.24;0" keyTimes="0;0.15;0.82;1" dur="12s" repeatCount="indefinite"/></circle>
</g>

<rect x="0" y="0" width="{W}" height="{H}" rx="20" fill="none" stroke="url(#bs)" stroke-width="1.4"/>
<rect x="0" y="0" width="{W}" height="170" rx="20" fill="url(#gl)" clip-path="url(#mc)"/>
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
    """Export unified JSON payload consumed by the Da-Ta interactive UI."""
    clean_stats = {k: v for k, v in stats.items() if k != "repo_meta"}
    return {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "identity": {
            "name": "Vikalp Sharma",
            "handle": "vikalp@smxf: ~",
            "org": "Vikalp-SMXF (SMXF)",
            "role": "Researcher at CloudTale",
            "mail": "m4xcyan@gmail.com",
            "eyebrow": "RESEARCH · SYSTEMS · AI · ROBOTICS",
            "focus": "Systems · AI · Robotics · UI · Game Dev",
        },
        "stats": clean_stats,
        "ticker": FOCUS_TICKER,
        "whoami": [
            {"title": t, "sub": s, "dark": d, "light": l, "category": c}
            for t, s, d, l, c in WHOAMI_ROWS
        ],
        "capabilities": SKILL_CAPABILITIES,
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

    measure_items: list[dict[str, Any]] = [
        {"key": "role", "text": "Researcher at CloudTale", "font_family": FONT_SANS, "font_size": "12.0", "font_weight": "600"},
    ]
    for tag in ["4 Pillars", f"{stats['language_count']} Languages", "50 Verified Skills"]:
        measure_items.append({"key": f"ctag:{tag}", "text": tag, "font_family": FONT_MONO, "font_size": "9.8", "font_weight": "600"})
    for _name, badge, _desc in SKILL_DOMAINS:
        measure_items.append({"key": f"plang:{badge}", "text": badge, "font_family": FONT_MONO, "font_size": "9.2", "font_weight": "600"})
    for sk in HERO_PILL_SKILLS:
        measure_items.append({"key": f"mskill:{sk}", "text": sk, "font_family": FONT_SANS, "font_size": "11.0", "font_weight": "500"})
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
    print("Generated dark.svg, light.svg, 6 buttons, and data/profile.json.")


if __name__ == "__main__":
    main()

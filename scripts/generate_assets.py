#!/usr/bin/env python3
"""Deterministic, Chromium-calibrated SVG asset generator for Vikalp-Sharma's GitHub profile."""

from __future__ import annotations

import html
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

FONT_SANS = (
    "-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,Helvetica,Arial,sans-serif"
)
FONT_MONO = (
    "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
)

SKILL_GROUPS = [
    {
        "title": "AI, Research & Automation",
        "accent_dark": "#22D3EE",
        "accent_light": "#0284C7",
        "begin": "0.0s",
        "icon": "spark",
        "skills": [
            "Artificial Intelligence (AI)",
            "Prompt Engineering",
            "Technical Research",
            "Debugging",
            "Alexa Skills Kit (ASK)",
            "Automation",
            "Test Automation Tools",
        ],
    },
    {
        "title": "Full-Stack, Python & UI Design",
        "accent_dark": "#A78BFA",
        "accent_light": "#6D28D9",
        "begin": "0.9s",
        "icon": "layers",
        "skills": [
            "Programming",
            "Full-Stack Development",
            "Back-End Web Development",
            "User Interface Design",
            "Mobile Interface Design",
            "Python (Programming Language)",
            "C++",
            "C (Programming Language)",
            "Flask",
            "Pandas (Software)",
            "Scikit-Learn",
            "Tkinter",
            "PIP",
            "Computer Science",
            "Computer Hardware",
        ],
    },
    {
        "title": "Robotics & Embedded Systems",
        "accent_dark": "#34D399",
        "accent_light": "#059669",
        "begin": "1.8s",
        "icon": "cpu",
        "skills": [
            "Robotics",
            "Robot Operating System (ROS)",
            "Robot Programming",
            "Robot Framework",
            "Robot Control",
            "Robotic Design",
            "Human-robot Interaction",
            "Robotic Welding",
            "Robotic Surgery",
            "Robot",
            "Arduino",
            "Arduino IDE",
            "ESP32 Microcontrollers",
            "ESP",
            "Esprit",
        ],
    },
    {
        "title": "Game Dev & Interactive Media",
        "accent_dark": "#F472B6",
        "accent_light": "#DB2777",
        "begin": "2.7s",
        "icon": "gamepad",
        "skills": [
            "Godot",
            "GDScript",
            "Game Development",
            "Game Design",
            "Game Programming",
            "Game Mechanics",
            "Game Testing",
            "Game Art",
            "Mobile Games",
            "Mobile Game Development",
            "Casual Games",
            "Video Games",
            "Video Game Production",
        ],
    },
]

FOCUS_TICKER = [
    "Systems, PQC & Audio DSP · Rust",
    "AI Tooling, MCP & RL · Python",
    "Wayland & MCU Firmware · C / C++",
    "3D Multi-Agent Sim · Godot 4",
    "AI, Prompt Eng & UI Design",
]

WHOAMI_ROWS = [
    (
        "AI, Prompt Engineering & Debugging",
        "On-device neural pipelines, MCP & automation",
        "#38BDF8",
        "#0284C7",
    ),
    (
        "Full-Stack, Systems & UI Engineering",
        "Rust, Python, C/C++, Flask & Liquid Glass UI",
        "#818CF8",
        "#4F46E5",
    ),
    (
        "Robotics, Embedded & Godot Game Dev",
        "ROS, ESP32, RP2040, Arduino & GDScript",
        "#34D399",
        "#059669",
    ),
]

TELEMETRY_ROWS = [
    ("org", "Vikalp-SMXF (SMXF)", "text"),
    ("stack", "Rust · Python · C/C++ · GDScript · Flask", "sub"),
    ("focus", "PQC · Audio DSP · AI · Robotics · MCU", "sub"),
    ("repos", "20 Public · Crypto, DSP, IDE, MCP, RL", "sub"),
    ("mail", "m4xcyan@gmail.com", "accent"),
]

BUTTONS = [
    {
        "file": "btn-github.svg",
        "label": "GitHub",
        "title": "Vikalp-Sharma on GitHub",
        "icon_type": "path",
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
        "icon_type": "stroke",
        "icon": (
            '<rect width="16" height="16" rx="3" fill="none" stroke="currentColor" '
            'stroke-opacity="0.85" stroke-width="1.5"/>'
            '<text x="8" y="11.8" text-anchor="middle" fill="currentColor" '
            'font-family="Arial,sans-serif" font-size="10" font-weight="bold">in</text>'
        ),
    },
    {
        "file": "btn-instagram.svg",
        "label": "Instagram",
        "title": "@m4xcyan on Instagram",
        "icon_type": "stroke",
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
        "icon_type": "path",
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
        "icon_type": "stroke",
        "icon": (
            '<rect x="0.5" y="2" width="15" height="12" rx="2.2" fill="none" '
            'stroke="currentColor" stroke-width="1.5"/>'
            '<path d="M1.6 3.5 L8 8.6 L14.4 3.5" fill="none" stroke="currentColor" '
            'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    },
]

FLAGSHIP_CARDS = [
    {
        "file": "card-ortho-ekr.svg",
        "name": "ORTHO-EKR",
        "domain": "POST-QUANTUM CRYPTO",
        "lang": "Rust",
        "lang_dark": "#FB923C",
        "lang_light": "#C2410C",
        "accent_dark": "#38BDF8",
        "accent_light": "#0284C7",
        "line1": "Five-layer orthogonal everlasting keychain & ratchet",
        "line2": "combining FrodoKEM, HQC & RBG3 entropy architecture.",
        "tags": ["forbid(unsafe_code)", "Edition 2024", "7/7 Security Tests"],
        "icon": "shield",
    },
    {
        "file": "card-mx5ic.svg",
        "name": "Mx5ic v2",
        "domain": "AUDIO DSP & NEURAL AI",
        "lang": "Rust",
        "lang_dark": "#FB923C",
        "lang_light": "#C2410C",
        "accent_dark": "#A78BFA",
        "accent_light": "#6D28D9",
        "line1": "Zero-alloc real-time 6-band Wiener ANC, spatial DSP,",
        "line2": "Liquid Glass OpenGL 3.3 studio & 0.58B Conformer AI.",
        "tags": ["Zero-Alloc RT", "PipeWire & Android", "0.58B Conformer"],
        "icon": "wave",
    },
    {
        "file": "card-darkmaxxer.svg",
        "name": "DarkMaxxer 2.0",
        "domain": "LOCAL AI WORKSPACE",
        "lang": "Rust + Py",
        "lang_dark": "#F472B6",
        "lang_light": "#DB2777",
        "accent_dark": "#F472B6",
        "accent_light": "#DB2777",
        "line1": "Native Rust local AI coding & agentic IDE engineered",
        "line2": "for running 70B+ GGUF models on consumer Windows.",
        "tags": ["Native Rust Core", "AirLLM / GGUF", "Zero Cloud"],
        "icon": "terminal",
    },
    {
        "file": "card-mxcp.svg",
        "name": "MXCP",
        "domain": "MCP BROWSER ENGINE",
        "lang": "Python",
        "lang_dark": "#34D399",
        "lang_light": "#059669",
        "accent_dark": "#34D399",
        "accent_light": "#059669",
        "line1": "Non-visual FastMCP 2.0 semantic DOM + CDP automation",
        "line2": "server eliminating screenshot token overhead for agents.",
        "tags": ["441 Tools", "FastMCP 2.0", "Win / Linux / macOS"],
        "icon": "globe",
    },
    {
        "file": "card-maix.svg",
        "name": "MAIX",
        "domain": "AI & RL ACADEMY",
        "lang": "HTML / JS",
        "lang_dark": "#60A5FA",
        "lang_light": "#2563EB",
        "accent_dark": "#22D3EE",
        "accent_light": "#0284C7",
        "line1": "Zero-build single-file handbook spanning neural basics,",
        "line2": "Transformers, PPO/DPO/GRPO, live RL labs & Voice AI.",
        "tags": ["57 Chapters", "Live 5x5 Q-Lab", "Built-In TTS"],
        "icon": "book",
    },
    {
        "file": "card-hdns.svg",
        "name": "HdnS",
        "domain": "3D RL SIMULATION",
        "lang": "GDScript",
        "lang_dark": "#38BDF8",
        "accent_dark": "#818CF8",
        "lang_light": "#0284C7",
        "accent_light": "#4F46E5",
        "line1": "Tri-window Godot 4 multi-agent Hide & Seek simulator",
        "line2": "with pure GDScript DQNs & procedural BSP 80m arenas.",
        "tags": ["Godot 4", "Pure GDScript DQN", "Tri-Window HUD"],
        "icon": "cube",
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
    inset_bg: str
    inset_op: str
    pill_bg: str
    pill_op: str
    border: str
    border_op: str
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
    win_op="0.86",
    title_bg="#0F172A",
    title_op="0.78",
    card_bg="#0F172A",
    card_op="0.76",
    inset_bg="#070D19",
    inset_op="0.90",
    pill_bg="#1E293B",
    pill_op="0.82",
    border="#FFFFFF",
    border_op="0.10",
    text_hi="#F8FAFC",
    text_mid="#CBD5E1",
    text_lo="#94A3B8",
    text_pill="#CBD5E1",
    ag_stops=("#38BDF8", "#818CF8", "#34D399", "#F472B6"),
    beam=("#38BDF8", "#818CF8"),
    aurora_op=("0.17", "0.14", "0.10"),
    shimmer="#FFFFFF",
    shimmer_op="0.18",
    badge_bg="#0EA5E9",
    badge_fg="#38BDF8",
    badge_stroke="#38BDF8",
    cursor="#22D3EE",
    dot_live="#10B981",
    dot_repo="#38BDF8",
    noise_op="0.018",
    sheen_op="0.035",
    scan_color="#FFFFFF",
    scan_op="0.012",
    use_shadow=False,
)

LIGHT = ThemePalette(
    name="light",
    canvas="#FFFFFF",
    win_bg="#F8FAFC",
    win_op="0.96",
    title_bg="#F1F5F9",
    title_op="0.95",
    card_bg="#FFFFFF",
    card_op="0.98",
    inset_bg="#F1F5F9",
    inset_op="0.92",
    pill_bg="#F1F5F9",
    pill_op="0.98",
    border="#0F172A",
    border_op="0.09",
    text_hi="#0F172A",
    text_mid="#334155",
    text_lo="#475569",
    text_pill="#334155",
    ag_stops=("#0284C7", "#4F46E5", "#059669", "#DB2777"),
    beam=("#0284C7", "#4F46E5"),
    aurora_op=("0.07", "0.055", "0.045"),
    shimmer="#0F172A",
    shimmer_op="0.07",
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
                        const el = document.getElementById('m' + i);
                        out.push(el.getComputedTextLength());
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
            scale = 0.56 if "monospace" in item["font_family"] else 0.52
            out[item["key"]] = round(len(item["text"]) * float(item["font_size"]) * scale, 2)
        return out


def render_domain_icon(kind: str, x: float, y: float, color: str) -> str:
    """Render a crisp 12x12 vector domain icon positioned at (x, y)."""
    icons = {
        "spark": (
            f'<path d="M6 0.5 L7.4 4.6 L11.5 6 L7.4 7.4 L6 11.5 L4.6 7.4 '
            f'L0.5 6 L4.6 4.6 Z" fill="none" stroke="{color}" stroke-width="1.25" '
            f'stroke-linejoin="round"/>'
        ),
        "layers": (
            f'<path d="M6 1 L11 3.6 L6 6.2 L1 3.6 Z M1 6.4 L6 9 L11 6.4 '
            f'M1 9.1 L6 11.7 L11 9.1" fill="none" stroke="{color}" '
            f'stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "cpu": (
            f'<rect x="3" y="3" width="6" height="6" rx="1.2" fill="none" '
            f'stroke="{color}" stroke-width="1.2"/>'
            f'<path d="M4.8 1v2 M7.2 1v2 M4.8 9v2 M7.2 9v2 '
            f'M1 4.8h2 M1 7.2h2 M9 4.8h2 M9 7.2h2" stroke="{color}" '
            f'stroke-width="1.2" stroke-linecap="round"/>'
        ),
        "gamepad": (
            f'<rect x="1" y="3" width="10" height="6.2" rx="2.6" fill="none" '
            f'stroke="{color}" stroke-width="1.2"/>'
            f'<path d="M3.8 5v2.2 M2.7 6.1h2.2" stroke="{color}" stroke-width="1.2" '
            f'stroke-linecap="round"/>'
            f'<circle cx="8.2" cy="5.5" r="0.7" fill="{color}"/>'
            f'<circle cx="9.2" cy="6.7" r="0.7" fill="{color}"/>'
        ),
        "shield": (
            f'<path d="M6 0.8 L10.6 2.6 V6.1 C10.6 8.8 8.6 10.6 6 11.5 '
            f'C3.4 10.6 1.4 8.8 1.4 6.1 V2.6 Z" fill="none" stroke="{color}" '
            f'stroke-width="1.25" stroke-linejoin="round"/>'
        ),
        "wave": (
            f'<path d="M1 6h1.6l1.3-3.5l1.9 7l1.8-5.2l1.4 3.2L10.3 6H11" '
            f'fill="none" stroke="{color}" stroke-width="1.25" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "terminal": (
            f'<rect x="1" y="1.5" width="10" height="9" rx="1.8" fill="none" '
            f'stroke="{color}" stroke-width="1.2"/>'
            f'<path d="M3.2 4.5 L5.2 6.2 L3.2 7.9 M6 7.9 H8.6" fill="none" '
            f'stroke="{color}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "globe": (
            f'<circle cx="6" cy="6" r="4.8" fill="none" stroke="{color}" stroke-width="1.2"/>'
            f'<ellipse cx="6" cy="6" rx="2.2" ry="4.8" fill="none" stroke="{color}" stroke-width="1.05"/>'
            f'<line x1="1.3" y1="6" x2="10.7" y2="6" stroke="{color}" stroke-width="1.05"/>'
        ),
        "book": (
            f'<path d="M1.5 2.2 C3.4 1.6 5 2 6 2.9 C7 2 8.6 1.6 10.5 2.2 V10 '
            f'C8.6 9.4 7 9.8 6 10.7 C5 9.8 3.4 9.4 1.5 10 Z M6 2.9 V10.7" '
            f'fill="none" stroke="{color}" stroke-width="1.2" stroke-linejoin="round"/>'
        ),
        "cube": (
            f'<path d="M6 1 L10.5 3.5 V8.5 L6 11 L1.5 8.5 V3.5 Z '
            f'M1.5 3.5 L6 6 L10.5 3.5 M6 6 V11" fill="none" stroke="{color}" '
            f'stroke-width="1.2" stroke-linejoin="round"/>'
        ),
    }
    return f'<g transform="translate({x:.1f}, {y:.1f})">{icons[kind]}</g>'


def pack_skill_rows(skills: list[str], widths: dict[str, float], max_w: float) -> list[list[tuple[str, float]]]:
    """Pack skill pills into rows within max_w without overflow."""
    pad_x = 18.0
    gap = 6.0
    pill_items = [(s, round(widths[f"skill:{s}"] + pad_x, 1)) for s in skills]
    rows: list[list[tuple[str, float]]] = []
    cur: list[tuple[str, float]] = []
    cur_w = 0.0
    for name, pw in pill_items:
        needed = pw if not cur else cur_w + gap + pw
        if needed <= max_w:
            cur.append((name, pw))
            cur_w = needed
        else:
            rows.append(cur)
            cur = [(name, pw)]
            cur_w = pw
    if cur:
        rows.append(cur)
    return rows


def build_hero_svg(theme: ThemePalette, widths: dict[str, float]) -> str:
    """Render the unified profile terminal SVG for the given theme."""
    t = theme
    W = 1200
    ds_attr = ' filter="url(#ds)"' if t.use_shadow else ""

    cx, cw = 450, 712
    inner_pad = 15
    card_gap = 11
    row_pitch = 27

    packed_groups = [pack_skill_rows(g["skills"], widths, cw - 2 * inner_pad) for g in SKILL_GROUPS]
    card_specs = []
    cur_y = 72
    for rows in packed_groups:
        ch = 39 + len(rows) * row_pitch + 9
        card_specs.append({"y": cur_y, "h": ch})
        cur_y += ch + card_gap
    content_bottom = cur_y - card_gap
    win_h = content_bottom + 18 - 18  # window starts at y=18, ends at content_bottom+18
    H = content_bottom + 36  # 18px outer padding below window
    tel_y = 400
    tel_h = content_bottom - tel_y
    left_w = 374

    # Measure badge and telemetry pill widths dynamically
    role_text = "Researcher at CloudTale"
    role_w = max(218.0, round(widths["role"] + 46.0, 1))
    role_x = 42.0
    role_text_x = role_x + 24.0 + (role_w - 24.0) / 2.0

    skills_badge_w = round(widths["badge_skills"] + 34.0, 1)
    repos_badge_w = round(widths["badge_repos"] + 34.0, 1)
    skills_badge_x = 1162.0 - skills_badge_w
    repos_badge_x = skills_badge_x - 8.0 - repos_badge_w

    # Build right-pane skill cards
    card_clips = []
    cards_svg = []
    for idx, (group, rows, spec) in enumerate(zip(SKILL_GROUPS, packed_groups, card_specs), start=1):
        cy, ch = spec["y"], spec["h"]
        accent = group["accent_dark"] if t.name == "dark" else group["accent_light"]
        card_clips.append(
            f'<clipPath id="cc{idx}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12"/></clipPath>'
        )

        count_label = f"{len(group['skills'])} skills"
        count_w = max(62.0, round(widths[f"count:{count_label}"] + 18.0, 1))
        count_x = cx + cw - inner_pad - count_w

        pills_out = []
        row_start_y = cy + 39
        for r_idx, row in enumerate(rows):
            px = float(cx + inner_pad)
            py = float(row_start_y + r_idx * row_pitch)
            for s_name, pw in row:
                esc = html.escape(s_name)
                pills_out.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="21.5" rx="10.75" '
                    f'fill="{t.pill_bg}" fill-opacity="{t.pill_op}" '
                    f'stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.7"/>'
                    f'<text x="{px + pw / 2:.1f}" y="{py + 14.3:.1f}" text-anchor="middle" '
                    f'fill="{t.text_pill}" font-family="{FONT_SANS}" font-size="10.4" '
                    f'font-weight="500">{esc}</text>'
                )
                px += pw + 6.0

        icon_svg = render_domain_icon(group["icon"], cx + inner_pad, cy + 13.5, accent)
        title_esc = html.escape(group["title"])
        cards_svg.append(
            f'''  <g>
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="{t.card_bg}" fill-opacity="{t.card_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"{ds_attr}/>
    <line x1="{cx + 14}" y1="{cy + 0.6}" x2="{cx + 178}" y2="{cy + 0.6}" stroke="{accent}" stroke-opacity="0.65" stroke-width="1.6" stroke-linecap="round"/>
    <rect x="308" y="{cy}" width="140" height="1.5" fill="{accent}" fill-opacity="0.72" clip-path="url(#cc{idx})">
      <animate attributeName="x" values="308;1200" begin="{group["begin"]}" dur="5.6s" repeatCount="indefinite"/>
    </rect>
    {icon_svg}
    <text x="{cx + inner_pad + 18}" y="{cy + 23.5}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="12.5" font-weight="700">{title_esc}</text>
    <circle cx="{count_x - 12:.1f}" cy="{cy + 19.5}" r="3.2" fill="{accent}">
      <animate attributeName="opacity" values="1;0.35;1" begin="{group["begin"]}" dur="3.4s" repeatCount="indefinite"/>
    </circle>
    <rect x="{count_x:.1f}" y="{cy + 10.5}" width="{count_w:.1f}" height="18" rx="9" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.34" stroke-width="0.65"/>
    <text x="{count_x + count_w / 2:.1f}" y="{cy + 22.8}" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="10" font-weight="600">{count_label}</text>
    {"".join(pills_out)}
  </g>'''
        )

    # Vertical slot ticker (20s loop, 5 items -> 4s per item, clean slide+fade, zero cursor overlap)
    ticker_items = []
    n_items = len(FOCUS_TICKER)
    slot_h = 26
    for i, item in enumerate(FOCUS_TICKER):
        # Timing window for item i inside 20s loop
        s = i / n_items
        enter = s + 0.025
        hold_end = s + 0.175
        exit_end = s + 0.200
        # Build discrete/spline transform & opacity timeline
        if i == 0:
            # Starts visible at y=0, slides up at exit_end, returns at end
            t_kt = f"0;{hold_end:.4f};{exit_end:.4f};0.9750;1"
            t_vals = f"0 0;0 0;0 -{slot_h};0 {slot_h};0 0"
            t_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1"
            o_kt = f"0;{hold_end:.4f};{exit_end:.4f};0.9750;1"
            o_vals = "1;1;0;0;1"
            o_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1"
            init_y = 0
            init_op = 1
        else:
            t_kt = f"0;{s:.4f};{enter:.4f};{hold_end:.4f};{exit_end:.4f};1"
            t_vals = f"0 {slot_h};0 {slot_h};0 0;0 0;0 -{slot_h};0 {slot_h}"
            t_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1;0 0 1 1"
            o_kt = f"0;{s:.4f};{enter:.4f};{hold_end:.4f};{exit_end:.4f};1"
            o_vals = "0;0;1;1;0;0"
            o_splines = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1;0 0 1 1"
            init_y = slot_h
            init_op = 0

        item_esc = html.escape(item)
        ticker_items.append(
            f'''    <g opacity="{init_op}" transform="translate(0,{init_y})">
      <animateTransform attributeName="transform" type="translate" values="{t_vals}" keyTimes="{t_kt}" calcMode="spline" keySplines="{t_splines}" dur="20s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="{o_vals}" keyTimes="{o_kt}" calcMode="spline" keySplines="{o_splines}" dur="20s" repeatCount="indefinite"/>
      <text x="84" y="206" fill="url(#ag)" font-family="{FONT_MONO}" font-size="12.2" font-weight="600">{item_esc}</text>
    </g>'''
        )

    # $ whoami rows
    whoami_svg = []
    for i, (title, sub, c_dark, c_light) in enumerate(WHOAMI_ROWS):
        ry = 281 + i * 38
        col = c_dark if t.name == "dark" else c_light
        whoami_svg.append(
            f'  <text x="64" y="{ry}" fill="{col}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">&gt;</text>\n'
            f'  <text x="78" y="{ry}" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="11.4" font-weight="600">{html.escape(title)}</text>\n'
            f'  <text x="78" y="{ry + 14}" fill="{t.text_lo}" font-family="{FONT_SANS}" font-size="10.1">{html.escape(sub)}</text>'
        )

    # Bottom-left telemetry rows (5 balanced rows, zero dead void)
    telemetry_svg = []
    for i, (k, v, style_kind) in enumerate(TELEMETRY_ROWS):
        ty = 427 + i * 28
        if style_kind == "text":
            v_col = t.text_hi
            v_fw = "600"
            v_ff = FONT_SANS
        elif style_kind == "accent":
            v_col = t.badge_fg
            v_fw = "600"
            v_ff = FONT_MONO
        else:
            v_col = t.text_mid
            v_fw = "500"
            v_ff = FONT_SANS
        divider = (
            f'<line x1="58" y1="{ty + 9}" x2="400" y2="{ty + 9}" stroke="{t.border}" stroke-opacity="0.055" stroke-width="0.6"/>'
            if i < len(TELEMETRY_ROWS) - 1
            else ""
        )
        telemetry_svg.append(
            f'  <text x="58" y="{ty}" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="11.2">-&gt; {k}</text>\n'
            f'  <text x="130" y="{ty}" fill="{v_col}" font-family="{v_ff}" font-size="11.5" font-weight="{v_fw}">{html.escape(v)}</text>\n'
            f'  {divider}'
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
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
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
    <stop offset="50%" stop-color="{b0}" stop-opacity="0.9"/>
    <stop offset="100%" stop-color="{b1}" stop-opacity="0"/>
  </linearGradient>

  <!-- Soft Aurora Mesh Gradients -->
  <radialGradient id="gb" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#0EA5E9" stop-opacity="{ao0}"/><stop offset="100%" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>
  <radialGradient id="gp" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#7C3AED" stop-opacity="{ao1}"/><stop offset="100%" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
  <radialGradient id="ge" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#10B981" stop-opacity="{ao2}"/><stop offset="100%" stop-color="#10B981" stop-opacity="0"/></radialGradient>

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
  {"<filter id=\"ds\" x=\"-3%\" y=\"-3%\" width=\"106%\" height=\"108%\"><feDropShadow dx=\"0\" dy=\"2\" stdDeviation=\"4\" flood-color=\"#0F172A\" flood-opacity=\"0.055\"/></filter>" if t.use_shadow else ""}
  <clipPath id="mc"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <clipPath id="badge_clip"><rect x="{role_x:.1f}" y="147" width="{role_w:.1f}" height="27" rx="13.5"/></clipPath>
  <clipPath id="ticker_clip"><rect x="82" y="189" width="328" height="{slot_h}"/></clipPath>
  {"".join(card_clips)}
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
  <ellipse cx="660" cy="500" rx="300" ry="180" fill="url(#ge)">
    <animate attributeName="cx" values="620;740;660;620" dur="16s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="510;440;520;510" dur="19s" repeatCount="indefinite"/>
  </ellipse>
</g>
<rect width="{W}" height="{H}" rx="18" filter="url(#nf)" opacity="{t.noise_op}" clip-path="url(#mc)"/>

<g clip-path="url(#mc)">
  <!-- Main Terminal Container -->
  <rect x="20" y="18" width="1160" height="{win_h}" rx="14" fill="{t.win_bg}" fill-opacity="{t.win_op}"{ds_attr}/>
  <rect x="20" y="18" width="1160" height="{win_h}" rx="14" fill="none" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"/>

  <!-- Window Titlebar -->
  <rect x="20" y="18" width="1160" height="38" rx="14" fill="{t.title_bg}" fill-opacity="{t.title_op}"/>
  <rect x="20" y="42" width="1160" height="14" fill="{t.title_bg}" fill-opacity="{t.title_op}"/>
  <line x1="20" y1="56" x2="1180" y2="56" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>

  <!-- Traveling Light Beam along Titlebar Divider -->
  <rect x="-180" y="55.2" width="180" height="1.6" fill="url(#beam)" clip-path="url(#mc)">
    <animate attributeName="x" values="-180;1220" dur="5.2s" repeatCount="indefinite"/>
  </rect>

  <circle cx="44" cy="37" r="5" fill="#FF5F57" fill-opacity="0.9"/><circle cx="62" cy="37" r="5" fill="#FEBC2E" fill-opacity="0.9"/><circle cx="80" cy="37" r="5" fill="#28C840" fill-opacity="0.9"/>
  <text x="600" y="41" text-anchor="middle" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="11.8" font-weight="600">vikalp@smxf: ~</text>

  <!-- Titlebar Right Telemetry (clean, zero CloudTale text) -->
  <rect x="{repos_badge_x:.1f}" y="26" width="{repos_badge_w:.1f}" height="22" rx="11" fill="{t.card_bg}" fill-opacity="0.9" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <circle cx="{repos_badge_x + 14:.1f}" cy="37" r="3.2" fill="{t.dot_repo}"/>
  <text x="{repos_badge_x + 24:.1f}" y="40.5" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="10" font-weight="600">20 REPOS</text>

  <rect x="{skills_badge_x:.1f}" y="26" width="{skills_badge_w:.1f}" height="22" rx="11" fill="{t.card_bg}" fill-opacity="0.9" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <circle cx="{skills_badge_x + 14:.1f}" cy="37" r="3.4" fill="{t.dot_live}">
    <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="{skills_badge_x + 24:.1f}" y="40.5" fill="{t.text_mid}" font-family="{FONT_MONO}" font-size="10" font-weight="600">50 VERIFIED SKILLS</text>

  <!-- ═══ LEFT COLUMN: IDENTITY, ROLE BADGE, FOCUS TICKER, $ whoami & TELEMETRY ═══ -->
  <g transform="translate(42, 74)">
    <rect x="0" y="0" width="16" height="16" rx="4.5" fill="{t.badge_bg}" fill-opacity="0.16" stroke="{t.badge_stroke}" stroke-opacity="0.4" stroke-width="0.8"/>
    <path d="M4.5 5.2 L7.5 8 L4.5 10.8 M8.5 10.8 H11.5" fill="none" stroke="{t.badge_fg}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <text x="66" y="86" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="1.1">SYSTEMS · AI · ROBOTICS · EMBEDDED</text>
  <text x="42" y="123" fill="{t.text_hi}" font-family="{FONT_SANS}" font-size="29" font-weight="700" letter-spacing="-0.4">I'm Vikalp Sharma</text>
  <rect x="42" y="132" width="256" height="2.5" rx="1.25" fill="url(#ag)" opacity="0.94"/>

  <!-- Blue Role Pill (ONLY place mentioning Researcher at CloudTale) -->
  <rect x="{role_x:.1f}" y="147" width="{role_w:.1f}" height="27" rx="13.5" fill="{t.badge_bg}" fill-opacity="0.14" stroke="{t.badge_stroke}" stroke-opacity="0.48" stroke-width="0.95"/>
  <circle cx="{role_x + 17:.1f}" cy="160.5" r="3.2" fill="{t.badge_fg}"/>
  <circle cx="{role_x + 17:.1f}" cy="160.5" r="3.2" fill="none" stroke="{t.badge_fg}" stroke-width="1" opacity="0">
    <animate attributeName="r" values="3.2;8.5" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.7;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="{role_text_x:.1f}" y="164.5" text-anchor="middle" fill="{t.badge_fg}" font-family="{FONT_SANS}" font-size="11.8" font-weight="600">{role_text}</text>
  <rect x="-80" y="147" width="64" height="27" fill="url(#badge_glint)" clip-path="url(#badge_clip)">
    <animate attributeName="x" values="-80;320;320" keyTimes="0;0.42;1" dur="4.8s" repeatCount="indefinite"/>
  </rect>

  <!-- Robust Focus Slot Ticker (font-metric-independent vertical slide+fade) -->
  <rect x="42" y="186" width="{left_w}" height="32" rx="8.5" fill="{t.inset_bg}" fill-opacity="{t.inset_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.75"/>
  <text x="54" y="206" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="12" font-weight="700">&gt;_</text>
  <rect x="74" y="196.5" width="2.5" height="12.5" rx="1" fill="{t.cursor}">
    <animate attributeName="opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
  <g clip-path="url(#ticker_clip)">
{chr(10).join(ticker_items)}
  </g>

  <!-- Integrated $ whoami Animated Terminal Card -->
  <rect x="42" y="230" width="{left_w}" height="158" rx="11" fill="{t.inset_bg}" fill-opacity="{t.inset_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"{ds_attr}/>
  <line x1="42" y1="258" x2="{42 + left_w}" y2="258" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.65"/>
  <text x="56" y="248" fill="{t.badge_fg}" font-family="{FONT_MONO}" font-size="11.2" font-weight="700">$ whoami</text>
  <rect x="118" y="238.5" width="6.5" height="11.5" rx="1" fill="{t.cursor}">
    <animate attributeName="opacity" values="0.9;0.1;0.9" dur="1.05s" repeatCount="indefinite"/>
  </rect>
  <text x="{42 + left_w - 14}" y="248" text-anchor="end" fill="{t.text_lo}" font-family="{FONT_MONO}" font-size="9.5">sys · profile</text>

  <!-- Animated Spotlight Band + Left Pulse Accent across whoami capability rows -->
  <rect x="50" y="266" width="{left_w - 16}" height="33" rx="7" fill="{w_color0}" fill-opacity="0.075">
    <animate attributeName="y" values="266;304;342;266" keyTimes="0;0.3333;0.6667;1" calcMode="spline" keySplines="0.4 0 0.2 1; 0.4 0 0.2 1; 0.4 0 0.2 1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="fill" values="{w_color0};{w_color1};{w_color2};{w_color0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
  </rect>
  <rect x="52" y="270" width="2.5" height="25" rx="1.25" fill="{w_color0}" opacity="0.92">
    <animate attributeName="y" values="270;308;346;270" keyTimes="0;0.3333;0.6667;1" calcMode="spline" keySplines="0.4 0 0.2 1; 0.4 0 0.2 1; 0.4 0 0.2 1" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="fill" values="{w_color0};{w_color1};{w_color2};{w_color0}" keyTimes="0;0.3333;0.6667;1" dur="9s" repeatCount="indefinite"/>
  </rect>

{chr(10).join(whoami_svg)}

  <!-- Telemetry Card (5 balanced rows, bottom aligned identically with right pane) -->
  <rect x="42" y="{tel_y}" width="{left_w}" height="{tel_h}" rx="11" fill="{t.card_bg}" fill-opacity="{t.card_op}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.85"{ds_attr}/>
{chr(10).join(telemetry_svg)}

  <!-- Vertical Separator -->
  <line x1="434" y1="72" x2="434" y2="{content_bottom}" stroke="{t.border}" stroke-opacity="{t.border_op}" stroke-width="0.75"/>

  <!-- ═══ RIGHT PANE: ALL 50 VERIFIED SKILLS ═══ -->
{chr(10).join(cards_svg)}
</g>

<!-- Floating Ambient Micro-Particles -->
<g clip-path="url(#mc)">
  <circle cx="110" cy="555" r="1.1" fill="{ag0}" opacity="0"><animate attributeName="cy" values="555;420;555" dur="13s" repeatCount="indefinite"/><animate attributeName="cx" values="110;122;110" dur="13s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.30;0.30;0" keyTimes="0;0.15;0.82;1" dur="13s" repeatCount="indefinite"/></circle>
  <circle cx="380" cy="530" r="0.9" fill="{ag1}" opacity="0"><animate attributeName="cy" values="530;370;530" dur="11s" repeatCount="indefinite"/><animate attributeName="cx" values="380;368;380" dur="11s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.26;0.26;0" keyTimes="0;0.15;0.8;1" dur="11s" repeatCount="indefinite"/></circle>
  <circle cx="720" cy="560" r="1.2" fill="{ag2}" opacity="0"><animate attributeName="cy" values="560;430;560" dur="15s" repeatCount="indefinite"/><animate attributeName="cx" values="720;736;720" dur="15s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.22;0.22;0" keyTimes="0;0.12;0.85;1" dur="15s" repeatCount="indefinite"/></circle>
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
    """Render a symmetric, dual-theme social action button SVG."""
    label = btn["label"]
    tw = widths[f"btn:{label}"]
    pad_l = 16.0
    icon_w = 16.0
    gap = 9.0
    pad_r = 16.0
    rect_w = round(pad_l + icon_w + gap + tw + pad_r, 1)
    svg_w = round(rect_w + 4.0, 1)
    svg_h = 46
    rect_h = 40
    text_x = pad_l + icon_w + gap + 2.0

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w:.0f} {svg_h}" width="{svg_w:.0f}" height="{svg_h}">
  <title>{html.escape(btn["title"])}</title>
  <style>
    .bg {{ fill: #0F172A; stroke: rgba(255,255,255,0.10); }}
    .hl {{ stroke: rgba(255,255,255,0.08); }}
    .text {{ fill: #F8FAFC; font-family: {FONT_SANS}; font-size: 13.5px; font-weight: 600; }}
    .icon {{ fill: #94A3B8; color: #94A3B8; }}
    @media (prefers-color-scheme: light) {{
      .bg {{ fill: #F8FAFC; stroke: rgba(15,23,42,0.09); filter: drop-shadow(0px 1px 2.5px rgba(15,23,42,0.07)); }}
      .hl {{ stroke: rgba(255,255,255,0.85); }}
      .text {{ fill: #0F172A; }}
      .icon {{ fill: #475569; color: #475569; }}
    }}
  </style>
  <rect x="2" y="2" width="{rect_w:.1f}" height="{rect_h}" rx="11.5" class="bg" stroke-width="1"/>
  <line x1="14" y1="2.8" x2="{rect_w - 10:.1f}" y2="2.8" class="hl" stroke-width="0.8" stroke-linecap="round"/>
  <g class="icon" transform="translate({pad_l + 2:.1f}, 14)">
    {btn["icon"]}
  </g>
  <text x="{text_x:.1f}" y="26.8" class="text">{html.escape(label)}</text>
</svg>
'''


def build_flagship_card_svg(card: dict[str, Any], widths: dict[str, float]) -> str:
    """Render a dual-theme clickable Bento card SVG (560x148) for a flagship repository."""
    W, H = 560, 148
    ad, al = card["accent_dark"], card["accent_light"]
    ld, ll = card["lang_dark"], card["lang_light"]
    lang_w = max(56.0, round(widths[f"lang:{card['lang']}"] + 20.0, 1))
    lang_x = W - 18.0 - lang_w

    tags_svg = []
    tx = 18.0
    for tag in card["tags"]:
        tw = widths[f"tag:{tag}"]
        pw = round(tw + 18.0, 1)
        tags_svg.append(
            f'<rect x="{tx:.1f}" y="109" width="{pw:.1f}" height="21" rx="10.5" class="tag-bg" stroke-width="0.7"/>'
            f'<text x="{tx + pw / 2:.1f}" y="123" text-anchor="middle" class="tag-text">{html.escape(tag)}</text>'
        )
        tx += pw + 7.0

    icon_dark = render_domain_icon(card["icon"], 18, 17.5, ad)
    icon_light = render_domain_icon(card["icon"], 18, 17.5, al)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <title>{html.escape(card["name"])} — {html.escape(card["domain"])}</title>
  <style>
    .card {{ fill: #0B1120; stroke: rgba(255,255,255,0.10); }}
    .accent-bar {{ stroke: {ad}; stroke-opacity: 0.72; }}
    .domain {{ fill: {ad}; font-family: {FONT_MONO}; font-size: 9.8px; font-weight: 700; letter-spacing: 0.9px; }}
    .title {{ fill: #F8FAFC; font-family: {FONT_SANS}; font-size: 16px; font-weight: 700; }}
    .desc {{ fill: #94A3B8; font-family: {FONT_SANS}; font-size: 11.4px; font-weight: 400; }}
    .lang-bg {{ fill: {ld}; fill-opacity: 0.14; stroke: {ld}; stroke-opacity: 0.38; }}
    .lang-txt {{ fill: {ld}; font-family: {FONT_MONO}; font-size: 10.2px; font-weight: 600; }}
    .tag-bg {{ fill: #1E293B; fill-opacity: 0.85; stroke: rgba(255,255,255,0.09); }}
    .tag-text {{ fill: #CBD5E1; font-family: {FONT_MONO}; font-size: 9.8px; font-weight: 500; }}
    .arrow {{ stroke: #64748B; fill: none; }}
    .ico-light {{ display: none; }}
    @media (prefers-color-scheme: light) {{
      .card {{ fill: #FFFFFF; stroke: rgba(15,23,42,0.10); filter: drop-shadow(0px 2px 6px rgba(15,23,42,0.05)); }}
      .accent-bar {{ stroke: {al}; stroke-opacity: 0.78; }}
      .domain {{ fill: {al}; }}
      .title {{ fill: #0F172A; }}
      .desc {{ fill: #475569; }}
      .lang-bg {{ fill: {ll}; fill-opacity: 0.10; stroke: {ll}; stroke-opacity: 0.30; }}
      .lang-txt {{ fill: {ll}; }}
      .tag-bg {{ fill: #F1F5F9; fill-opacity: 1; stroke: rgba(15,23,42,0.09); }}
      .tag-text {{ fill: #334155; }}
      .arrow {{ stroke: #94A3B8; }}
      .ico-dark {{ display: none; }}
      .ico-light {{ display: inline; }}
    }}
  </style>
  <rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="13" class="card" stroke-width="0.9"/>
  <line x1="18" y1="2.6" x2="154" y2="2.6" class="accent-bar" stroke-width="2" stroke-linecap="round"/>

  <g class="ico-dark">{icon_dark}</g>
  <g class="ico-light">{icon_light}</g>
  <text x="36" y="27" class="domain">{html.escape(card["domain"])}</text>

  <rect x="{lang_x:.1f}" y="14" width="{lang_w:.1f}" height="20" rx="10" class="lang-bg" stroke-width="0.7"/>
  <text x="{lang_x + lang_w / 2:.1f}" y="27.4" text-anchor="middle" class="lang-txt">{html.escape(card["lang"])}</text>

  <text x="18" y="54" class="title">{html.escape(card["name"])}</text>
  <path d="M{W - 31} 49 H{W - 21} M{W - 25} 45.5 L{W - 21} 49 L{W - 25} 52.5" class="arrow" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>

  <text x="18" y="74" class="desc">{html.escape(card["line1"])}</text>
  <text x="18" y="90" class="desc">{html.escape(card["line2"])}</text>

  {"".join(tags_svg)}
</svg>
'''


def main() -> None:
    measure_items: list[dict[str, Any]] = [
        {"key": "role", "text": "Researcher at CloudTale", "font_family": FONT_SANS, "font_size": "11.8", "font_weight": "600"},
        {"key": "badge_skills", "text": "50 VERIFIED SKILLS", "font_family": FONT_MONO, "font_size": "10", "font_weight": "600"},
        {"key": "badge_repos", "text": "20 REPOS", "font_family": FONT_MONO, "font_size": "10", "font_weight": "600"},
    ]
    for g in SKILL_GROUPS:
        cnt = f"{len(g['skills'])} skills"
        measure_items.append({"key": f"count:{cnt}", "text": cnt, "font_family": FONT_MONO, "font_size": "10", "font_weight": "600"})
        for s in g["skills"]:
            measure_items.append({"key": f"skill:{s}", "text": s, "font_family": FONT_SANS, "font_size": "10.4", "font_weight": "500"})

    for b in BUTTONS:
        measure_items.append({"key": f"btn:{b['label']}", "text": b["label"], "font_family": FONT_SANS, "font_size": "13.5", "font_weight": "600"})

    for c in FLAGSHIP_CARDS:
        measure_items.append({"key": f"lang:{c['lang']}", "text": c["lang"], "font_family": FONT_MONO, "font_size": "10.2", "font_weight": "600"})
        for tag in c["tags"]:
            measure_items.append({"key": f"tag:{tag}", "text": tag, "font_family": FONT_MONO, "font_size": "9.8", "font_weight": "500"})

    widths = measure_text_widths(measure_items)
    print(f"Measured {len(widths)} text items via Chromium.")

    (ROOT / "dark.svg").write_text(build_hero_svg(DARK, widths), encoding="utf-8")
    (ROOT / "light.svg").write_text(build_hero_svg(LIGHT, widths), encoding="utf-8")

    for btn in BUTTONS:
        (ROOT / btn["file"]).write_text(build_button_svg(btn, widths), encoding="utf-8")

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for card in FLAGSHIP_CARDS:
        (ASSETS_DIR / card["file"]).write_text(build_flagship_card_svg(card, widths), encoding="utf-8")

    print("Generated dark.svg, light.svg, 5 buttons, and 6 flagship cards.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Generates Apple-inspired Liquid Glass, Dynamic Island, WatchOS StandBy,
and App Store Mesh-Squircle SVG widgets for NightAI707 with premium SMIL
animations (spline easing, staggered entrances, breathing glows, parallax
mesh drifts, refraction sweeps) and live GitHub GraphQL telemetry.
Zero external dependencies (Python 3 stdlib only).
"""

import base64
import json
import math
import os
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime

USERNAME = os.environ.get("GITHUB_USERNAME", "NightAI707")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Helvetica Neue', sans-serif"
FONT_MONO = "'SF Mono', 'JetBrains Mono', Menlo, monospace"

# Apple-quality cubic bezier easing (ease-in-out like iOS spring)
EASE = "0.42 0 0.58 1"         # standard ease-in-out
EASE_OUT = "0 0.55 0.45 1"     # decelerate
EASE_SPRING = "0.34 1.56 0.64 1"  # overshoot spring

COMMON_DEFS = """
  <defs>
    <linearGradient id="cardDark" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#16161a"/>
      <stop offset="100%" stop-color="#0b0b0d"/>
    </linearGradient>
    <linearGradient id="cardRim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.28"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.18"/>
      <animate attributeName="x1" values="0%;40%;0%" dur="9s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
      <animate attributeName="y1" values="0%;25%;0%" dur="11s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="tideArea" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0a84ff" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#0a84ff" stop-opacity="0.0"/>
    </linearGradient>
    <radialGradient id="liquidGlassCaustic" cx="30%" cy="25%" r="65%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.065"/>
      <stop offset="55%" stop-color="#64d2ff" stop-opacity="0.025"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
      <animate attributeName="cx" values="22%;78%;22%" dur="12s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
      <animate attributeName="cy" values="20%;75%;20%" dur="15s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
    </radialGradient>
    <linearGradient id="liquidEdgeHighlight" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.06"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.06"/>
      <animate attributeName="x1" values="-40%;60%;-40%" dur="8s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
      <animate attributeName="x2" values="40%;140%;40%" dur="8s" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" repeatCount="indefinite"/>
    </linearGradient>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="bigGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
"""

PRO_DIGITS = {
    "0": "M22,10 L118,10 L130,22 L130,78 L118,90 L22,90 L10,78 L10,22 Z M36,30 L36,70 L104,70 L104,30 Z",
    "1": "M36,10 L84,10 L84,90 L58,90 L58,30 L36,30 Z",
    "2": "M12,10 L118,10 L130,22 L130,48 L118,60 L38,60 L38,70 L130,70 L130,90 L12,90 L12,50 L24,38 L104,38 L104,30 L12,30 Z",
    "3": "M12,10 L118,10 L130,22 L130,42 L118,50 L130,58 L130,78 L118,90 L12,90 L12,70 L102,70 L102,59 L40,59 L40,41 L102,41 L102,30 L12,30 Z",
    "4": "M10,10 L38,10 L38,44 L98,44 L98,10 L126,10 L126,90 L98,90 L98,64 L22,64 L10,52 Z",
    "5": "M12,10 L128,10 L128,30 L38,30 L38,40 L118,40 L130,52 L130,78 L118,90 L12,90 L12,70 L102,70 L102,60 L24,60 L12,48 Z",
    "6": "M22,10 L126,10 L126,30 L38,30 L38,40 L118,40 L130,52 L130,78 L118,90 L22,90 L10,78 L10,22 Z M38,59 L38,71 L102,71 L102,59 Z",
    "7": "M12,10 L130,10 L130,30 L84,90 L54,90 L98,30 L12,30 Z",
    "8": "M22,10 L118,10 L130,22 L130,42 L118,50 L130,58 L130,78 L118,90 L22,90 L10,78 L10,58 L22,50 L10,42 L10,22 Z M38,29 L38,41 L102,41 L102,29 Z M38,59 L38,71 L102,71 L102,59 Z",
    "9": "M22,10 L118,10 L130,22 L130,78 L118,90 L14,90 L14,70 L102,70 L102,60 L22,60 L10,48 L10,22 Z M38,29 L38,41 L102,41 L102,29 Z",
}


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fetch_github_data(local_json_path: str | None = None) -> dict:
    if local_json_path and os.path.exists(local_json_path):
        with open(local_json_path, "r", encoding="utf-8-sig") as f:
            return json.load(f)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN environment variable and no local JSON provided.")

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "NightAI707-Profile-Generator",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_metrics(data: dict) -> dict:
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = cal["totalContributions"]
    weeks = cal["weeks"]
    days = []
    weekly_totals = []
    for w in weeks:
        w_sum = 0
        for d in w["contributionDays"]:
            days.append((d["date"], d["contributionCount"]))
            w_sum += d["contributionCount"]
        weekly_totals.append((w["contributionDays"][0]["date"] if w["contributionDays"] else "", w_sum))

    monthly = defaultdict(int)
    for dt_str, cnt in days:
        monthly[dt_str[:7]] += cnt
    sorted_months = sorted(monthly.keys())[-8:]
    month_bars = [(datetime.strptime(m, "%Y-%m").strftime("%b").upper(), monthly[m]) for m in sorted_months]

    active_days = sum(1 for _, c in days if c > 0)
    longest = 0
    run = 0
    for _, c in days:
        if c > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    current_streak = 0
    if days:
        idx = len(days) - 1
        if days[idx][1] == 0 and idx > 0 and days[idx - 1][1] > 0:
            idx -= 1
        while idx >= 0 and days[idx][1] > 0:
            current_streak += 1
            idx -= 1

    return {
        "total": total,
        "month_bars": month_bars,
        "weekly_totals": weekly_totals[-20:],
        "active_days": active_days,
        "total_days": len(days),
        "longest_streak": longest,
        "current_streak": current_streak,
    }


# ─────────────────────────────────────────────
# DYNAMIC ISLAND — Apple Live Activity pill
# ─────────────────────────────────────────────
def build_dynamic_island(m: dict) -> str:
    w, h = 840, 72
    pw, ph = 460, 56
    px, py = (w - pw) / 2, (h - ph) / 2
    r = ph / 2

    logo_path = os.path.join(OUT_DIR, "elera-logo.png")
    logo_b64 = ""
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as lf:
            logo_b64 = base64.b64encode(lf.read()).decode("ascii")

    # Siri-style waveform bars with spline easing and staggered phase
    wave_bars = [
        (8, "#ff2d55"), (16, "#ff5e3a"), (24, "#ff9f0a"),
        (14, "#30d158"), (22, "#0a84ff"), (16, "#bf5af2"), (10, "#ff2d55"),
    ]
    bars_svg = []
    wx0 = px + 188
    for i, (bh, col) in enumerate(wave_bars):
        bx = wx0 + i * 7.5
        by = h / 2 - bh / 2
        min_h = max(4, bh * 0.3)
        min_y = h / 2 - min_h / 2
        dur = f"{0.8 + i * 0.12:.2f}s"
        begin = f"{i * 0.08:.2f}s"
        bars_svg.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="3.6" height="{bh}" rx="1.8" fill="{col}" opacity="0">'
            # Entrance: fade in with delay
            f'<animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="{begin}" fill="freeze"/>'
            # Breathing height
            f'<animate attributeName="height" values="{bh};{min_h:.0f};{bh}" dur="{dur}" begin="{begin}" '
            f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{by:.1f};{min_y:.1f};{by:.1f}" dur="{dur}" begin="{begin}" '
            f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
            f'</rect>'
        )

    streak_frac = min(1.0, max(0.18, m["current_streak"] / 14.0))
    ring_r = 12
    circ = 2 * math.pi * ring_r
    dash = circ * streak_frac

    logo_elem = (
        f'<image href="data:image/png;base64,{logo_b64}" x="{px + 42:.1f}" y="{h/2 - 12:.1f}" width="60" height="24" opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" dur="0.8s" begin="0.15s" fill="freeze"/>'
        f'</image>'
        if logo_b64
        else f'<text x="{px + 42:.1f}" y="{h/2 + 5:.1f}" font-family="{FONT_SANS}" font-size="14" font-weight="600" fill="#ffffff">Elera</text>'
    )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <clipPath id="diClipV5">
      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{r}"/>
    </clipPath>
    <!-- Fluid Liquid Glass ambient caustics -->
    <radialGradient id="diCausticLeft" cx="15%" cy="100%" r="55%">
      <stop offset="0%" stop-color="#30d158" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
      <animate attributeName="cx" values="10%;26%;10%" dur="8s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <radialGradient id="diCausticRight" cx="85%" cy="100%" r="55%">
      <stop offset="0%" stop-color="#0a84ff" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
      <animate attributeName="cx" values="90%;74%;90%" dur="9.5s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <linearGradient id="diRim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.12"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.12"/>
      <animate attributeName="x1" values="-30%;50%;-30%" dur="7s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="x2" values="50%;130%;50%" dur="7s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </linearGradient>
  </defs>

  <!-- Pill background with fluid liquid glass caustics -->
  <g clip-path="url(#diClipV5)">
    <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000000"/>
    <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="url(#diCausticLeft)"/>
    <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="url(#diCausticRight)"/>
  </g>

  <!-- Fluid specular glass rim -->
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{r}" fill="none" stroke="url(#diRim)" stroke-width="1.3"/>

  <!-- Pulsing green dot — smooth breathing with spline easing -->
  <circle cx="{px + 26}" cy="{h/2}" r="4.2" fill="#30d158" filter="url(#softGlow)" opacity="0">
    <animate attributeName="opacity" values="0;1;0.35;1" dur="2.8s" begin="0.3s"
             calcMode="spline" keySplines="{EASE};{EASE};{EASE}" repeatCount="indefinite" fill="freeze"/>
    <animate attributeName="r" values="4.2;5.2;4.2" dur="2.8s" begin="0.3s"
             calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
  </circle>

  <!-- Elera logo with fade-in -->
  {logo_elem}

  <!-- "dev" label -->
  <text x="{px + 110}" y="{h/2 + 4:.1f}" font-family="{FONT_MONO}" font-size="10.5" fill="#636366" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="0.4s" fill="freeze"/>
    dev
  </text>

  <!-- Siri waveform bars -->
  {''.join(bars_svg)}

  <!-- Commit count with fade-in -->
  <text x="{px + pw - 46}" y="{h/2 + 4.5:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="500" fill="#d1d1d6" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="0.5s" fill="freeze"/>
    {m['total']} commits
  </text>

  <!-- Streak ring background -->
  <circle cx="{px + pw - 24}" cy="{h/2}" r="{ring_r}" stroke="#1c1c1e" stroke-width="3.4" fill="none"/>
  <!-- Streak ring arc — draw-in with spline easing -->
  <circle cx="{px + pw - 24}" cy="{h/2}" r="{ring_r}" stroke="#0a84ff" stroke-width="3.4" stroke-linecap="round" fill="none"
          stroke-dasharray="0 {circ:.1f}" transform="rotate(-90 {px + pw - 24} {h/2})">
    <animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" dur="1.6s" begin="0.4s"
             calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>
    <!-- Subtle glow breathing after draw-in -->
    <animate attributeName="stroke-opacity" values="0.9;1;0.75;1;0.9" dur="4s" begin="2s"
             calcMode="spline" keySplines="{EASE};{EASE};{EASE};{EASE}" repeatCount="indefinite"/>
  </circle>
</svg>
"""


# ─────────────────────────────────────────────
# BIO WIDGET — About card with glass sheen
# ─────────────────────────────────────────────
def build_bio_widget() -> str:
    w, h = 412, 224
    pills = [
        (0, 102, "Gen-AI", "0s"),
        (110, 114, "Open Source", "0.15s"),
        (232, 122, "Cybersecurity", "0.3s"),
    ]
    pill_svg = []
    for px, pw, label, delay in pills:
        pill_svg.append(
            f'<g transform="translate({px}, 0)" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="{delay}" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="{px} 6" to="{px} 0" dur="0.6s" begin="{delay}" '
            f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
            f'<rect width="{pw}" height="28" rx="14" fill="#ffffff" fill-opacity="0.08" stroke="#ffffff" stroke-opacity="0.18" stroke-width="0.9">'
            f'<animate attributeName="fill-opacity" values="0.06;0.16;0.06" dur="5s" begin="{delay}" '
            f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
            f'</rect>'
            f'<text x="{pw/2}" y="18" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="500" fill="#f5f5f7">{label}</text>'
            f'</g>'
        )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <clipPath id="bioClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26"/></clipPath>
  </defs>
  <g clip-path="url(#bioClip)">
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26" fill="url(#cardDark)"/>
    <!-- Fluid Liquid Glass internal caustic drift -->
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26" fill="url(#liquidGlassCaustic)"/>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26" fill="none" stroke="url(#cardRim)" stroke-width="1.1"/>
  <line x1="28" y1="2" x2="{w-28}" y2="2" stroke="url(#liquidEdgeHighlight)" stroke-width="1.1"/>

  <!-- ABOUT label — fade in -->
  <text x="26" y="36" font-family="{FONT_SANS}" font-size="12" font-weight="600" letter-spacing="0.8" fill="#8e8e93" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="0.1s" fill="freeze"/>
    ABOUT
  </text>

  <!-- Name — slide up + fade in -->
  <text x="26" y="68" font-family="{FONT_SANS}" font-size="18" font-weight="600" fill="#f5f5f7" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="0.2s" fill="freeze"/>
    Night Edge
  </text>

  <!-- Description lines — staggered fade in -->
  <text x="26" y="96" font-family="{FONT_SANS}" font-size="13.5" fill="#d1d1d6" opacity="0">
    <animate attributeName="opacity" from="0" to="0.9" dur="0.5s" begin="0.35s" fill="freeze"/>
    Student at IIT Patna and founder of Elera AI.
  </text>
  <text x="26" y="116" font-family="{FONT_SANS}" font-size="13.5" fill="#d1d1d6" opacity="0">
    <animate attributeName="opacity" from="0" to="0.9" dur="0.5s" begin="0.45s" fill="freeze"/>
    Building AI-powered creative tools and
  </text>
  <text x="26" y="136" font-family="{FONT_SANS}" font-size="13.5" fill="#d1d1d6" opacity="0">
    <animate attributeName="opacity" from="0" to="0.9" dur="0.5s" begin="0.55s" fill="freeze"/>
    intelligent systems across Python, TS, and Lua.
  </text>

  <!-- Tag pills with staggered entrance + breathing -->
  <g transform="translate(26, 164)">
    {''.join(pill_svg)}
  </g>
</svg>
"""


# ─────────────────────────────────────────────
# COMMITS COUNTER — Mesh gradient + Korataki numerals
# ─────────────────────────────────────────────
def build_counter_widget(m: dict) -> str:
    w, h = 204, 224
    total_val = int(m["total"])
    if total_val >= 1000:
        label = f"{total_val / 1000:.1f}k"
        digit_paths = [
            f'<g opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.8s" begin="0.3s" calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
            f'<text x="102" y="132" text-anchor="middle" font-family="\'SF Pro Display\', \'Segoe UI\', system-ui, sans-serif" '
            f'font-size="62" font-weight="900" letter-spacing="-2" fill="#ffffff" fill-opacity="0.25" filter="url(#bigGlow)">{label}'
            f'<animate attributeName="fill-opacity" values="0.18;0.52;0.18" dur="4s" begin="0.3s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
            f'</text>'
            f'<text x="102" y="132" text-anchor="middle" font-family="\'SF Pro Display\', \'Segoe UI\', system-ui, sans-serif" '
            f'font-size="62" font-weight="900" letter-spacing="-2" fill="#ffffff" fill-opacity="0.97">{label}</text>'
            f'</g>'
        ]
    else:
        num_str = str(total_val)
        n = len(num_str)
        scale = 0.96 if n == 1 else (0.58 if n == 2 else 0.40)
        digit_w = 140 * scale
        gap = 6 * scale
        total_w = n * digit_w + (n - 1) * gap
        start_x = (w - total_w) / 2
        start_y = (h - 100 * scale) / 2 + 4

        digit_paths = []
        for i, ch in enumerate(num_str):
            d = PRO_DIGITS.get(ch, PRO_DIGITS["0"])
            dx = start_x + i * (digit_w + gap)
            delay = f"{0.3 + i * 0.15:.2f}s"
            digit_paths.append(
                f'<g transform="translate({dx:.1f},{start_y:.1f}) scale({scale:.3f})" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.8s" begin="{delay}" '
                f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
                f'<path d="{d}" fill="#ffffff" fill-opacity="0.22" fill-rule="evenodd" filter="url(#bigGlow)">'
                f'<animate attributeName="fill-opacity" values="0.18;0.52;0.18" dur="4s" begin="{delay}" '
                f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                f'</path>'
                f'<path d="{d}" fill="#ffffff" fill-opacity="0.97" fill-rule="evenodd"/>'
                f'</g>'
            )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <clipPath id="meshClipV3">
      <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="25"/>
    </clipPath>
    <linearGradient id="meshBaseV3" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ff6b4a"/>
      <stop offset="50%" stop-color="#ff9a44"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <!-- Drifting mesh blobs with parallax timing -->
    <radialGradient id="blobOrangeV3" cx="20%" cy="22%" r="62%">
      <stop offset="0%" stop-color="#ff5e3a" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ff5e3a" stop-opacity="0"/>
      <animate attributeName="cx" values="15%;40%;15%" dur="10s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="cy" values="18%;38%;18%" dur="8.5s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <radialGradient id="blobBlueV3" cx="46%" cy="82%" r="54%">
      <stop offset="0%" stop-color="#60a5fa" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#93c5fd" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#60a5fa" stop-opacity="0"/>
      <animate attributeName="cx" values="40%;68%;40%" dur="12s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="cy" values="85%;62%;85%" dur="10s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <radialGradient id="blobPinkV3" cx="85%" cy="85%" r="55%">
      <stop offset="0%" stop-color="#f472b6" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#f472b6" stop-opacity="0"/>
      <animate attributeName="cx" values="90%;65%;90%" dur="11s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="cy" values="88%;60%;88%" dur="9s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <!-- Extra warm glow blob for richness -->
    <radialGradient id="blobWarmV3" cx="65%" cy="20%" r="50%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0"/>
      <animate attributeName="cx" values="68%;42%;68%" dur="13s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="cy" values="18%;45%;18%" dur="11s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <linearGradient id="meshRimV3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.62"/>
      <stop offset="40%" stop-color="#ffffff" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.75"/>
      <animate attributeName="x1" values="0%;50%;0%" dur="9s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;100%;0%" dur="9s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#meshClipV3)">
    <rect width="{w}" height="{h}" fill="url(#meshBaseV3)"/>
    <rect width="{w}" height="{h}" fill="url(#blobOrangeV3)"/>
    <rect width="{w}" height="{h}" fill="url(#blobBlueV3)"/>
    <rect width="{w}" height="{h}" fill="url(#blobPinkV3)"/>
    <rect width="{w}" height="{h}" fill="url(#blobWarmV3)"/>
  </g>
  <!-- Glass rim -->
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="25" fill="none" stroke="url(#meshRimV3)" stroke-width="1.4"/>
  <!-- COMMITS label -->
  <text x="22" y="32" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" letter-spacing="0.8" fill="#ffffff" fill-opacity="0" >
    <animate attributeName="fill-opacity" from="0" to="0.92" dur="0.5s" begin="0.1s" fill="freeze"/>
    COMMITS
  </text>
  <!-- Korataki digits with staggered entrance -->
  {''.join(digit_paths)}
  <!-- Footer label -->
  <text x="22" y="200" font-family="{FONT_SANS}" font-size="12" font-weight="500" fill="#ffffff" fill-opacity="0">
    <animate attributeName="fill-opacity" from="0" to="0.9" dur="0.5s" begin="0.6s" fill="freeze"/>
    Last 365 days
  </text>
</svg>
"""


# ─────────────────────────────────────────────
# ACTIVITY RINGS — WatchOS-style with draw-in + breathing glow
# ─────────────────────────────────────────────
def build_rings_widget(m: dict) -> str:
    w, h = 204, 224
    cx, cy = 102, 114
    rings = [
        (56, "#fa114f", min(1.0, max(0.18, m["total"] / 100.0)), "0.2s", "#ff6b81"),
        (42, "#92e82a", min(1.0, max(0.18, m["active_days"] / 60.0)), "0.5s", "#b8f847"),
        (28, "#00d4ff", min(1.0, max(0.18, m["longest_streak"] / 30.0)), "0.8s", "#66e8ff"),
    ]
    ring_svg = []
    for r, col, frac, delay, glow_col in rings:
        circ = 2 * math.pi * r
        dash = circ * frac
        ring_svg.append(
            # Background track
            f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-opacity="0.14" stroke-width="10" fill="none"/>'
            # Glow layer behind the arc
            f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{glow_col}" stroke-width="14" stroke-linecap="round" fill="none" '
            f'stroke-dasharray="0 {circ:.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#bigGlow)" opacity="0.4">'
            f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" dur="1.8s" begin="{delay}" '
            f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
            f'<animate attributeName="opacity" values="0.3;0.6;0.3" dur="3.5s" begin="2s" '
            f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
            f'</circle>'
            # Main arc
            f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-width="10" stroke-linecap="round" fill="none" '
            f'stroke-dasharray="0 {circ:.1f}" transform="rotate(-90 {cx} {cy})">'
            f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" dur="1.8s" begin="{delay}" '
            f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
            f'<animate attributeName="stroke-opacity" values="0.88;1;0.82;1;0.88" dur="4.5s" begin="2s" '
            f'calcMode="spline" keySplines="{EASE};{EASE};{EASE};{EASE}" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Legend labels with staggered fade-in
    legend = [
        (34, f"{m['total']}c", "#fa114f", "1.5s"),
        (102, f"{m['active_days']}d", "#92e82a", "1.7s"),
        (170, f"{m['longest_streak']}s", "#00d4ff", "1.9s"),
    ]
    legend_svg = []
    for lx, ltxt, lcol, ldelay in legend:
        anchor = "middle" if lx == 102 else ("end" if lx == 170 else "start")
        legend_svg.append(
            f'<text x="{lx}" y="198" text-anchor="{anchor}" font-family="{FONT_MONO}" font-size="10.5" fill="{lcol}" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{ldelay}" fill="freeze"/>'
            f'{ltxt}</text>'
        )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26" fill="url(#cardDark)" stroke="url(#cardRim)" stroke-width="1.1"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="26" fill="url(#liquidGlassCaustic)"/>
  <line x1="26" y1="2" x2="{w-26}" y2="2" stroke="url(#liquidEdgeHighlight)" stroke-width="1.1"/>
  <text x="22" y="34" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" letter-spacing="0.8" fill="#8e8e93" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="0.1s" fill="freeze"/>
    ACTIVITY
  </text>
  {''.join(ring_svg)}
  {''.join(legend_svg)}
</svg>
"""


# ─────────────────────────────────────────────
# TELEMETRY ROW — Monthly bars + Contribution Pulse
# ─────────────────────────────────────────────
def build_telemetry_row(m: dict) -> str:
    w, h = 840, 184
    bars = m["month_bars"]
    max_v = max([v for _, v in bars] + [1])
    total_8m = sum(v for _, v in bars)

    left_bars = []
    bx0 = 32
    bar_top = 64
    bar_h = 72
    bar_bottom = bar_top + bar_h  # 136
    for i, (lbl, val) in enumerate(bars):
        bx = bx0 + i * 44
        delay = f"{0.12 + i * 0.08:.2f}s"
        val_delay = f"{0.6 + i * 0.08:.2f}s"

        # Subtle glass track capsule
        track = (
            f'<rect x="{bx}" y="{bar_top}" width="22" height="{bar_h}" rx="11" '
            f'fill="#ffffff" fill-opacity="0.04" stroke="#ffffff" stroke-opacity="0.06" stroke-width="0.8"/>'
        )

        if val > 0:
            bh = max(18, round((val / max_v) * bar_h))
            by = bar_bottom - bh
            bar_fill = (
                f'<rect x="{bx}" y="{bar_bottom}" width="22" height="0" rx="11" fill="url(#activeBarGrad)" filter="url(#softGlow)">'
                f'<animate attributeName="height" from="0" to="{bh}" dur="0.95s" begin="{delay}" '
                f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
                f'<animate attributeName="y" from="{bar_bottom}" to="{by}" dur="0.95s" begin="{delay}" '
                f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
                f'<animate attributeName="height" values="{bh};{max(14, bh-4)};{bh}" dur="4s" begin="1.6s" '
                f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                f'<animate attributeName="y" values="{by};{bar_bottom - max(14, bh-4)};{by}" dur="4s" begin="1.6s" '
                f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                f'</rect>'
            )
            val_lbl = (
                f'<text x="{bx+11}" y="{by - 6}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="#ffffff" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{val_delay}" fill="freeze"/>'
                f'{val}</text>'
            )
            month_lbl = (
                f'<text x="{bx+11}" y="156" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#f5f5f7" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{val_delay}" fill="freeze"/>'
                f'{lbl}</text>'
            )
        else:
            # Clean minimal Apple Screen-Time style baseline indicator for 0-commit months
            bar_fill = (
                f'<rect x="{bx+4}" y="{bar_bottom - 6}" width="14" height="4" rx="2" fill="#ffffff" fill-opacity="0.14" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{delay}" fill="freeze"/>'
                f'</rect>'
            )
            val_lbl = (
                f'<text x="{bx+11}" y="{bar_bottom - 12}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" fill="#636366" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="0.7" dur="0.4s" begin="{val_delay}" fill="freeze"/>'
                f'0</text>'
            )
            month_lbl = (
                f'<text x="{bx+11}" y="156" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="#636366" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{val_delay}" fill="freeze"/>'
                f'{lbl}</text>'
            )

        left_bars.append(track + bar_fill + val_lbl + month_lbl)

    weekly = m["weekly_totals"]
    max_w = max([v for _, v in weekly] + [1])
    gx, gy, gw, gh = 446, 58, 362, 78
    pts = []
    for i, (_, v) in enumerate(weekly):
        x = gx + (i / max(1, len(weekly) - 1)) * gw
        y = gy + gh - (v / max_w) * (gh - 8)
        pts.append((x, y, v))

    line_d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        x0, y0, _ = pts[i - 1]
        x1, y1, _ = pts[i]
        mx = (x0 + x1) / 2
        line_d += f" C {mx:.1f} {y0:.1f}, {mx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"
    area_d = line_d + f" L {pts[-1][0]:.1f} {gy + gh} L {pts[0][0]:.1f} {gy + gh} Z"

    # Calculate total path length approximation for draw-in
    path_len = 0
    for i in range(1, len(pts)):
        dx = pts[i][0] - pts[i-1][0]
        dy = pts[i][1] - pts[i-1][1]
        path_len += math.sqrt(dx*dx + dy*dy)
    path_len = max(600, int(path_len * 1.4))

    peak = max(pts, key=lambda p: p[2])
    peak_dot = (
        f'<circle cx="{peak[0]:.1f}" cy="{peak[1]:.1f}" r="0" fill="#0a84ff" filter="url(#bigGlow)" opacity="0">'
        f'<animate attributeName="r" from="0" to="4.5" dur="0.5s" begin="2s" '
        f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
        f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="2s" fill="freeze"/>'
        f'<animate attributeName="r" values="4;6.5;4" dur="2.8s" begin="2.5s" '
        f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
        f'</circle>'
        if peak[2] > 0 else ""
    )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <linearGradient id="activeBarGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#64d2ff"/>
      <stop offset="100%" stop-color="#0a84ff"/>
    </linearGradient>
  </defs>
  <!-- Left card: Monthly Output -->
  <rect x="1" y="1" width="410" height="{h-2}" rx="26" fill="url(#cardDark)" stroke="url(#cardRim)" stroke-width="1.1"/>
  <rect x="1" y="1" width="410" height="{h-2}" rx="26" fill="url(#liquidGlassCaustic)"/>
  <line x1="28" y1="2" x2="384" y2="2" stroke="url(#liquidEdgeHighlight)" stroke-width="1.1"/>
  <text x="26" y="34" font-family="{FONT_SANS}" font-size="12" font-weight="600" letter-spacing="0.8" fill="#8e8e93" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="0.05s" fill="freeze"/>
    MONTHLY OUTPUT
  </text>
  <text x="384" y="34" text-anchor="end" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="#0a84ff" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="0.15s" fill="freeze"/>
    {total_8m} Commits · 8M
  </text>
  <line x1="28" y1="100" x2="384" y2="100" stroke="#ffffff" stroke-opacity="0.05" stroke-dasharray="3 4" stroke-width="1"/>
  <line x1="28" y1="64" x2="384" y2="64" stroke="#ffffff" stroke-opacity="0.05" stroke-dasharray="3 4" stroke-width="1"/>
  {''.join(left_bars)}

  <!-- Right card: Contribution Pulse -->
  <rect x="427" y="1" width="412" height="{h-2}" rx="26" fill="url(#cardDark)" stroke="url(#cardRim)" stroke-width="1.1"/>
  <rect x="427" y="1" width="412" height="{h-2}" rx="26" fill="url(#liquidGlassCaustic)"/>
  <line x1="454" y1="2" x2="812" y2="2" stroke="url(#liquidEdgeHighlight)" stroke-width="1.1"/>
  <text x="452" y="34" font-family="{FONT_SANS}" font-size="12" font-weight="600" letter-spacing="0.8" fill="#8e8e93" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="0.05s" fill="freeze"/>
    CONTRIBUTION PULSE
  </text>
  <text x="812" y="34" text-anchor="end" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="#0a84ff" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="0.15s" fill="freeze"/>
    20 Weeks
  </text>
  <line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="#ffffff" stroke-opacity="0.08" stroke-width="1"/>

  <!-- Area fill with fade-in -->
  <path d="{area_d}" fill="url(#tideArea)" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="1.2s" begin="0.8s"
             calcMode="spline" keySplines="{EASE}" fill="freeze"/>
  </path>

  <!-- Pulse line with smooth draw-in -->
  <path d="{line_d}" fill="none" stroke="#0a84ff" stroke-width="2.4" filter="url(#softGlow)"
        stroke-dasharray="{path_len}" stroke-dashoffset="{path_len}">
    <animate attributeName="stroke-dashoffset" from="{path_len}" to="0" dur="2s" begin="0.6s"
             calcMode="spline" keySplines="{EASE}" fill="freeze"/>
  </path>

  <!-- Peak dot — appear after draw-in with breathing -->
  {peak_dot}
</svg>
"""


# ─────────────────────────────────────────────
# CORE STACK — Apple App Store mesh-squircle mosaic
# ─────────────────────────────────────────────
def build_stack_spotlight() -> str:
    w, h = 840, 316

    # Per-app official brand colors preserving the exact 6 mesh gradient directions & dark/black base
    APP_MESH_PRESETS = [
        ("#060d14", "#3776AB", ("50%", "85%"), "#FFD43B", ("15%", "65%"), "dark_top"),   # 0: Python (Blue & Yellow + Black)
        ("#050c18", "#3178C6", ("18%", "15%"), "#1e40af", ("68%", "78%"), "dual"),       # 1: TypeScript (TS Blue + Deep Blue)
        ("#121002", "#F7DF1E", ("50%", "78%"), "#FDE047", ("50%", "90%"), "dark_top"),   # 2: JavaScript (JS Yellow)
        ("#140603", "#EE4C2C", ("22%", "22%"), "#FF7A59", ("78%", "76%"), "dual"),       # 3: PyTorch (PyTorch Orange/Coral)
        ("#1a0b00", "#FF6F00", ("10%", "15%"), "#FFA800", ("88%", "85%"), "dark_core"),  # 4: TensorFlow (TF Orange/Amber)
        ("#04121a", "#087EA4", ("50%", "50%"), "#61DAFB", ("50%", "50%"), "core_glow"),  # 5: React (React Cyan)
        ("#050507", "#71717a", ("50%", "85%"), "#d4d4d8", ("15%", "65%"), "dark_top"),   # 6: Next.js (Monochrome Black/Silver)
        ("#031204", "#339933", ("18%", "15%"), "#68A063", ("68%", "78%"), "dual"),       # 7: Node.js (Node Green)
        ("#03101a", "#2496ED", ("50%", "78%"), "#0DB7ED", ("50%", "90%"), "dark_top"),   # 8: Docker (Docker Blue)
        ("#140603", "#F1502F", ("22%", "22%"), "#DE4C36", ("78%", "76%"), "dual"),       # 9: Git (Git Orange-Red)
        ("#04041a", "#3b82f6", ("10%", "15%"), "#1d4ed8", ("88%", "85%"), "dark_core"),  # 10: Lua (Lua Navy/Blue)
        ("#03101c", "#0078D4", ("50%", "50%"), "#00BCF2", ("50%", "50%"), "core_glow"),  # 11: Windows (Windows Blue + Cyan)
        ("#031318", "#06B6D4", ("50%", "85%"), "#38BDF8", ("15%", "65%"), "dark_top"),   # 12: Tailwind CSS (Cyan/Sky)
        ("#030f1a", "#00A2FF", ("18%", "15%"), "#0074BD", ("68%", "78%"), "dual"),       # 13: 3D Cube (Blue)
        ("#030f1a", "#00A2FF", ("50%", "78%"), "#38BDF8", ("50%", "90%"), "dark_top"),   # 14: Roblox Studio (Studio Blue)
        ("#030e18", "#007ACC", ("22%", "22%"), "#1F9CF0", ("78%", "76%"), "dual"),       # 15: VS Code (VS Code Blue)
        ("#050507", "#e4e4e7", ("10%", "15%"), "#0070F3", ("88%", "85%"), "dark_core"),  # 16: Vercel (Black/White + Blue)
        ("#0d1117", "#6e5494", ("50%", "50%"), "#a371f7", ("50%", "50%"), "core_glow"),  # 17: GitHub (Charcoal + Purple)
        ("#14060c", "#F24E1E", ("50%", "85%"), "#A259FF", ("15%", "65%"), "dark_top"),   # 18: Figma (Red-Orange + Purple)
        ("#140a02", "#F38020", ("18%", "15%"), "#FAAE40", ("68%", "78%"), "dual"),       # 19: Cloud/Cloudflare (Orange/Amber)
    ]

    icons = [
        '<path fill="#ffffff" d="M11.9 2C7.3 2 7.6 4 7.6 4v2.1h4.4v.6H5.8S2.5 6.3 2.5 11s2.9 4.5 2.9 4.5h1.7v-2.2s-.1-2.9 2.8-2.9h4.6s2.6 0 2.6-2.5V4.4S17.5 2 11.9 2zm-2.5 1.4a.8.8 0 1 1 0 1.6.8.8 0 0 1 0-1.6z"/><path fill="#ffffff" fill-opacity="0.78" d="M12.1 22c4.6 0 4.3-2 4.3-2v-2.1H12v-.6h6.2s3.3.4 3.3-4.3-2.9-4.5-2.9-4.5h-1.7v2.2s.1 2.9-2.8 2.9H9.5s-2.6 0-2.6 2.5v3.5S6.5 22 12.1 22zm2.5-1.4a.8.8 0 1 1 0-1.6.8.8 0 0 1 0-1.6z"/>',
        '<path fill="#ffffff" d="M13.5 12.6H11v6.9H9.1v-6.9H6.6V11h6.9v1.6zm1.1 5.1c.6.4 1.4.6 2.2.6.9 0 1.5-.3 1.5-.9 0-.5-.4-.8-1.4-1.2-1.5-.5-2.4-1.2-2.4-2.5 0-1.5 1.2-2.5 3.1-2.5.9 0 1.7.2 2.2.5l-.5 1.5c-.4-.2-1-.4-1.7-.4-.8 0-1.3.3-1.3.8 0 .5.4.8 1.5 1.2 1.6.6 2.3 1.3 2.3 2.6 0 1.5-1.1 2.6-3.4 2.6-1 0-2-.3-2.6-.7l.5-1.6z"/>',
        '<path fill="#ffffff" d="M10.8 16.9c0 1.6-.9 2.4-2.3 2.4-1 0-1.7-.5-2.1-1.2l1.3-.8c.2.4.5.6.9.6.5 0 .8-.2.8-1v-5.3h1.4v5.3zm2.6.2c.4.6.9 1 1.7 1 .7 0 1.2-.3 1.2-.8 0-.5-.4-.7-1.2-1.1l-.4-.2c-1.2-.5-2-1.1-2-2.4 0-1.2.9-2.1 2.4-2.1 1 0 1.8.4 2.3 1.3l-1.2.8c-.3-.5-.6-.7-1.1-.7-.5 0-.8.3-.8.7 0 .5.3.7 1.1 1l.4.2c1.4.6 2.2 1.2 2.2 2.5 0 1.4-1.1 2.2-2.6 2.2-1.5 0-2.4-.7-2.9-1.6l1.3-.8z"/>',
        '<path fill="#ffffff" d="M12 2.2L6.3 7.9a8 8 0 1 0 11.4 0l-1.8 1.8a5.5 5.5 0 1 1-7.8 0L12 5.8V2.2z"/><circle cx="15.5" cy="6.2" r="1.5" fill="#ffffff"/>',
        '<path fill="#ffffff" d="M12 2L3.5 6.8v3.6l5-2.8v11.6l3.5 2V7.8l5 2.8v3.6l3.5-2V6.8L12 2zm3.5 9.8v3.4l2.8-1.6v-3.4l-2.8 1.6z"/>',
        '<circle cx="12" cy="12" r="2.2" fill="#ffffff"/><ellipse cx="12" cy="12" rx="9.5" ry="3.7" stroke="#ffffff" stroke-width="1.4" fill="none"/><ellipse cx="12" cy="12" rx="9.5" ry="3.7" transform="rotate(60 12 12)" stroke="#ffffff" stroke-width="1.4" fill="none"/><ellipse cx="12" cy="12" rx="9.5" ry="3.7" transform="rotate(120 12 12)" stroke="#ffffff" stroke-width="1.4" fill="none"/>',
        '<circle cx="12" cy="12" r="9.5" fill="none" stroke="#ffffff" stroke-width="1.5"/><path d="M8.5 16V8l8.2 10.5M15.5 8v4.8" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round"/>',
        '<path fill="#ffffff" d="M12 2l8.6 5v10L12 22l-8.6-5V7L12 2zm0 2.5L5.6 8.2v7.6L12 19.5l6.4-3.7V8.2L12 4.5z"/><path fill="#ffffff" d="M12 8.2l3.8 2.2v3.2L12 15.8l-3.8-2.2v-3.2L12 8.2z"/>',
        '<path fill="#ffffff" d="M13 8h2v2h-2V8zm-3 0h2v2h-2V8zm0-3h2v2h-2V5zm-3 3h2v2H7V8zm-3 0h2v2H4V8zm3-3h2v2H7V5zm14.5 5.4c-.5-.4-1.6-.5-2.3-.3-.2-1.3-1-2.3-2-2.8l-.4-.2-.2.4c-.3.6-.4 1.5-.1 2.2.2.5.6.9 1 1.2H2.2l-.1.6c-.2 1.8.3 3.7 1.4 5 1.1 1.3 2.8 2 4.9 2 4.4 0 7.7-2 9.4-5.7.6 0 2-.1 2.7-1.3.1-.1.5-.8.2-1.1z"/>',
        '<path fill="#ffffff" d="M21.6 11.1L12.9 2.4a1.3 1.3 0 0 0-1.8 0L9.3 4.2l2.3 2.3a1.5 1.5 0 0 1 1.9 1.9l2.2 2.2a1.5 1.5 0 1 1-.9.9l-2.1-2.1v5.5a1.5 1.5 0 1 1-1.2 0V9.3a1.5 1.5 0 0 1-.8-2L8.4 5 2.4 11a1.3 1.3 0 0 0 0 1.8l8.7 8.7a1.3 1.3 0 0 0 1.8 0l8.7-8.7a1.3 1.3 0 0 0 0-1.7z"/>',
        '<circle cx="12" cy="12.5" r="8" fill="#ffffff" fill-opacity="0.18" stroke="#ffffff" stroke-width="1.5"/><circle cx="14.5" cy="9.5" r="2.2" fill="#ffffff"/><circle cx="19" cy="5.5" r="2" fill="#ffffff"/>',
        '<path fill="#ffffff" d="M3 3h8.5v8.5H3V3zm9.5 0H21v8.5h-8.5V3zM3 12.5h8.5V21H3v-8.5zm9.5 0H21V21h-8.5v-8.5z"/>',
        '<path fill="#ffffff" d="M12 6c-3 0-4.8 1.5-5.5 4.5 1.1-1.5 2.4-2 3.8-1.7.8.2 1.4.8 2.1 1.5 1.1 1.1 2.3 2.4 5.1 2.4 3 0 4.8-1.5 5.5-4.5-1.1 1.5-2.4 2-3.8 1.7-.8-.2-1.4-.8-2.1-1.5C16 7.3 14.8 6 12 6zm-5.5 6.8c-3 0-4.8 1.5-5.5 4.5 1.1-1.5 2.4-2 3.8-1.7.8.2 1.4.8 2.1 1.5 1.1 1.1 2.3 2.4 5.1 2.4 3 0 4.8-1.5 5.5-4.5-1.1 1.5-2.4 2-3.8 1.7-.8-.2-1.4-.8-2.1-1.5-1.1-1.1-2.3-2.4-5.1-2.4z"/>',
        '<path fill="#ffffff" d="M12 2L2 7v10l10 5 10-5V7L12 2zm0 2.5L19.5 8.5 12 12.5 4.5 8.5 12 4.5z"/>',
        '<path fill="#ffffff" fill-rule="evenodd" d="M6.4 2.4L21.6 6.4 17.6 21.6 2.4 17.6 6.4 2.4zm3.9 7.9l3.4.9-.9 3.4-3.4-.9.9-3.4z"/>',
        '<path fill="#ffffff" d="M21 3.5L16.8 1.5 9.2 8.8 5.2 5.8 3.2 7.2l4.2 3.8-4.2 3.8 2 1.4 4-3 7.6 7.3 4.2-2V3.5zm-4.2 11.7L12.5 12l4.3-3.2v6.4z"/>',
        '<path fill="#ffffff" d="M21 4L12 21 3 4l9 3 9-3z"/>',
        '<path fill="#ffffff" d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.8c-2.8.6-3.4-1.2-3.4-1.2-.5-1.1-1.1-1.4-1.1-1.4-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.6.3-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.6 0 0 .8-.3 2.7 1a9.4 9.4 0 0 1 5 0c1.9-1.3 2.7-1 2.7-1 .5 1.3.2 2.3.1 2.6.6.7 1 1.6 1 2.7 0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/>',
        '<circle cx="9.5" cy="7.5" r="2.5" fill="#ffffff"/><circle cx="14.5" cy="7.5" r="2.5" fill="#ffffff" fill-opacity="0.7"/><circle cx="9.5" cy="12.5" r="2.5" fill="#ffffff" fill-opacity="0.85"/><circle cx="14.5" cy="12.5" r="2.5" fill="#ffffff"/><circle cx="9.5" cy="17.5" r="2.5" fill="#ffffff"/>',
        '<path fill="#ffffff" d="M18.5 10.5A6.5 6.5 0 0 0 6.2 8.2 5 5 0 0 0 6.5 18h11.5a4 4 0 0 0 .5-7.5z"/>',
    ]

    sq = 72
    gap_x = 12
    gap_y = 12
    pitch = sq + gap_x  # 84px per column -> 10 columns = 840px seamless loop
    strip_w = 10 * pitch
    sx = gap_x / 2      # 6px left margin so strip is evenly spaced
    col_offsets = [24, 6, 32, 10, 26, 2, 22, 8, 28, 14]

    defs_extra = []
    cols_svg = []
    for col in range(10):
        tx = sx + col * pitch
        base_y = 110 + col_offsets[col]

        # Levitation: longer, smoother, with spline easing
        dur = 5.5 + (col % 5) * 1.1
        begin = (col * 0.42) % 3.0
        col_items = []
        for row in range(2):
            idx = col + row * 10
            base_c, b1c, (b1x, b1y), b2c, (b2x, b2y), mode = APP_MESH_PRESETS[idx]
            ipath = icons[idx]
            ty = base_y + row * (sq + gap_y)
            uid = f"mesh_{idx}"
            entrance_delay = f"{0.05 * idx:.2f}s"

            if mode == "dark_core":
                grad = (
                    f'<radialGradient id="{uid}_a" cx="50%" cy="50%" r="62%">'
                    f'<stop offset="0%" stop-color="#09020e" stop-opacity="0.96"/>'
                    f'<stop offset="55%" stop-color="{b2c}" stop-opacity="0.78"/>'
                    f'<stop offset="100%" stop-color="{b1c}" stop-opacity="0.98"/>'
                    f'<animate attributeName="r" values="55%;74%;55%" dur="5.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="cx" values="43%;57%;43%" dur="7s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="cy" values="44%;56%;44%" dur="6s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'</radialGradient>'
                )
            elif mode == "core_glow":
                grad = (
                    f'<radialGradient id="{uid}_a" cx="50%" cy="50%" r="54%">'
                    f'<stop offset="0%" stop-color="{b2c}" stop-opacity="0.98"/>'
                    f'<stop offset="48%" stop-color="{b1c}" stop-opacity="0.88"/>'
                    f'<stop offset="100%" stop-color="{base_c}" stop-opacity="0.98"/>'
                    f'<animate attributeName="r" values="48%;70%;48%" dur="5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="cx" values="42%;58%;42%" dur="6.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="cy" values="42%;58%;42%" dur="7.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'</radialGradient>'
                )
            else:
                b1x_v = int(b1x[:-1])
                b1y_v = int(b1y[:-1])
                b2x_v = int(b2x[:-1])
                b2y_v = int(b2y[:-1])
                grad = (
                    f'<radialGradient id="{uid}_a" cx="{b1x}" cy="{b1y}" r="66%">'
                    f'<stop offset="0%" stop-color="{b1c}" stop-opacity="0.96"/>'
                    f'<stop offset="100%" stop-color="{base_c}" stop-opacity="0"/>'
                    f'<animate attributeName="cx" values="{max(5, b1x_v-16)}%;{min(95, b1x_v+20)}%;{max(5, b1x_v-16)}%" dur="6.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="cy" values="{max(5, b1y_v-14)}%;{min(95, b1y_v+14)}%;{max(5, b1y_v-14)}%" dur="7.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="r" values="58%;78%;58%" dur="6s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'</radialGradient>'
                    f'<radialGradient id="{uid}_b" cx="{b2x}" cy="{b2y}" r="62%">'
                    f'<stop offset="0%" stop-color="{b2c}" stop-opacity="0.92"/>'
                    f'<stop offset="100%" stop-color="{base_c}" stop-opacity="0"/>'
                    f'<animate attributeName="cx" values="{min(95, b2x_v+16)}%;{max(5, b2x_v-20)}%;{min(95, b2x_v+16)}%" dur="7.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'<animate attributeName="cy" values="{min(95, b2y_v+14)}%;{max(5, b2y_v-16)}%;{min(95, b2y_v+14)}%" dur="6.5s" begin="{begin:.2f}s" '
                    f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                    f'</radialGradient>'
                )
            defs_extra.append(grad)
            defs_extra.append(f'<clipPath id="cp_{idx}"><rect x="{tx:.1f}" y="{ty:.1f}" width="{sq}" height="{sq}" rx="18"/></clipPath>')

            ix = tx + (sq - 38) / 2
            iy = ty + (sq - 38) / 2
            fill_layers = (
                f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{sq}" height="{sq}" fill="url(#{uid}_a)"/>'
                if mode in ("dark_core", "core_glow")
                else f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{sq}" height="{sq}" fill="url(#{uid}_a)"/><rect x="{tx:.1f}" y="{ty:.1f}" width="{sq}" height="{sq}" fill="url(#{uid}_b)"/>'
            )

            # Each squircle has staggered fade-in entrance
            col_items.append(
                f'<g opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{entrance_delay}" '
                f'calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>'
                f'<g clip-path="url(#cp_{idx})">'
                f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{sq}" height="{sq}" fill="{base_c}"/>'
                f'{fill_layers}'
                f'</g>'
                f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{sq}" height="{sq}" rx="18" fill="none" stroke="#ffffff" stroke-opacity="0.28" stroke-width="1.1">'
                f'<animate attributeName="stroke-opacity" values="0.18;0.38;0.18" dur="{4.5 + (col % 3) * 0.8:.1f}s" begin="{begin:.2f}s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
                f'</rect>'
                f'<svg x="{ix:.1f}" y="{iy:.1f}" width="38" height="38" viewBox="0 0 24 24">{ipath}</svg>'
                f'</g>'
            )

        # Smooth column levitation with spline easing
        cols_svg.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0,0; 0,-8; 0,0" dur="{dur:.1f}s" begin="{begin:.2f}s" '
            f'calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>'
            f'{"".join(col_items)}'
            f'</g>'
        )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <clipPath id="stackClipV3">
      <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28"/>
    </clipPath>
    <linearGradient id="bottomFadeV3" x1="0%" y1="76%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0b0b0d" stop-opacity="0"/>
      <stop offset="100%" stop-color="#0b0b0d" stop-opacity="0.90"/>
    </linearGradient>
    <linearGradient id="leftEdgeFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f0f12" stop-opacity="0.96"/>
      <stop offset="100%" stop-color="#0f0f12" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rightEdgeFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f0f12" stop-opacity="0"/>
      <stop offset="100%" stop-color="#0f0f12" stop-opacity="0.96"/>
    </linearGradient>
    {''.join(defs_extra)}
  </defs>
  <g clip-path="url(#stackClipV3)">
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="url(#cardDark)"/>
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="url(#liquidGlassCaustic)"/>
    <!-- Title with fade-in -->
    <text x="{w/2}" y="66" text-anchor="middle" font-family="{FONT_SANS}" font-size="36" font-weight="700" letter-spacing="-1" fill="#ffffff" opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.8s" begin="0.1s"
               calcMode="spline" keySplines="{EASE_OUT}" fill="freeze"/>
      Core Stack
    </text>
    <!-- Seamless infinite horizontal carousel -->
    <g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-{strip_w} 0" dur="22s" repeatCount="indefinite"/>
      <g id="stackStrip">
        {''.join(cols_svg)}
      </g>
      <use href="#stackStrip" x="{strip_w}"/>
    </g>
    <rect width="{w}" height="{h}" fill="url(#bottomFadeV3)"/>
    <rect x="0" y="90" width="44" height="{h-90}" fill="url(#leftEdgeFade)"/>
    <rect x="{w-44}" y="90" width="44" height="{h-90}" fill="url(#rightEdgeFade)"/>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="none" stroke="url(#cardRim)" stroke-width="1.2"/>
  <line x1="30" y1="2" x2="{w-30}" y2="2" stroke="url(#liquidEdgeHighlight)" stroke-width="1.1"/>
</svg>
"""


# ─────────────────────────────────────────────
# LINK PILLS — Liquid Glass capsules
# ─────────────────────────────────────────────
def build_link_pill(title: str, c_left: str, c_right: str) -> str:
    w, h = 274, 72
    r = h / 2
    uid = "".join(ch for ch in title.lower() if ch.isalnum())
    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <clipPath id="clip_{uid}_v3">
      <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r-1.5}"/>
    </clipPath>
    <linearGradient id="horiz_{uid}_v3" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c_left}" stop-opacity="0.92"/>
      <stop offset="48%" stop-color="{c_left}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{c_right}" stop-opacity="0.92"/>
    </linearGradient>
    <linearGradient id="vertFade_{uid}_v3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.94"/>
      <stop offset="32%" stop-color="#000000" stop-opacity="0.55"/>
      <stop offset="64%" stop-color="#000000" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.24"/>
    </linearGradient>
    <radialGradient id="btmGlow_{uid}_v3" cx="50%" cy="100%" r="75%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.46"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      <animate attributeName="cx" values="30%;70%;30%" dur="7s"
               calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <linearGradient id="rim_{uid}_v3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="35%" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="75%" stop-color="#ffffff" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.92"/>
      <animate attributeName="x1" values="0%;45%;0%" dur="8s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;85%;0%" dur="8s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="topCaustic_{uid}_v3" cx="25%" cy="0%" r="70%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      <animate attributeName="cx" values="20%;80%;20%" dur="9s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#clip_{uid}_v3)">
    <rect width="{w}" height="{h}" fill="#000000"/>
    <rect width="{w}" height="{h}" fill="url(#horiz_{uid}_v3)"/>
    <rect width="{w}" height="{h}" fill="url(#vertFade_{uid}_v3)"/>
    <rect width="{w}" height="{h}" fill="url(#btmGlow_{uid}_v3)"/>
    <rect width="{w}" height="{h}" fill="url(#topCaustic_{uid}_v3)"/>
  </g>
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r-1.5}" fill="none" stroke="url(#rim_{uid}_v3)" stroke-width="1.5"/>

  <!-- Label with fade-in -->
  <text x="28" y="42" font-family="{FONT_SANS}" font-size="17" font-weight="500" letter-spacing="-0.2" fill="#f5f5f7" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="0.1s" fill="freeze"/>
    {esc(title)}
  </text>

  <!-- Arrow circle -->
  <circle cx="{w-36}" cy="{h/2}" r="22" fill="#ffffff"/>
  <!-- Arrow with smooth nudge animation (spline easing) -->
  <path d="M{w-44} {h/2} H{w-28} M{w-34} {h/2-6} L{w-28} {h/2} L{w-34} {h/2+6}" stroke="{c_right}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <animateTransform attributeName="transform" type="translate" values="0,0; 3,0; 0,0" dur="2.8s"
                      calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
  </path>
</svg>
"""


# ─────────────────────────────────────────────
# HERO WORDMARK — Y2K Cyber-Mecha Lockup (KEIOS-inspired)
# ─────────────────────────────────────────────
def build_title_svg() -> str:
    w, h = 840, 152

    # Custom faceted cyber-mecha glyphs in 0..72 height, slanted via skewX(-24)
    # Centered horizontally at x=420 (visual span ~95..745 -> midpoint 420)
    glyphs = [
        # (x_offset, path_d)
        (131, "M-10,0 L16,0 L42,42 L42,0 L58,0 L58,72 L36,72 L12,30 L12,72 L-4,72 L-4,14 Z"),  # N (top-left spur)
        (197, "M0,0 L18,0 L18,72 L0,72 Z"),  # I
        (223, "M12,0 L64,0 L56,15 L18,15 L18,57 L48,57 L48,43 L30,43 L36,30 L64,30 L64,72 L8,72 L0,62 L0,12 Z"),  # G
        (295, "M0,0 L17,0 L17,28 L45,28 L45,0 L62,0 L62,72 L45,72 L45,43 L17,43 L17,72 L0,72 Z"),  # H
        (365, "M-8,0 L64,0 L56,15 L36,15 L36,72 L19,72 L19,15 L0,15 Z"),  # T (left spur)
        # --- WORD GAP ---
        (455, "M10,0 L68,0 L60,15 L18,15 L18,29 L54,29 L48,42 L18,42 L18,57 L64,57 L58,72 L0,72 L0,12 Z"),  # E
        (529, "M0,0 L50,0 L64,14 L64,58 L50,72 L0,72 Z M17,15 L17,57 L44,57 L47,52 L47,20 L44,15 Z"),  # D
        (601, "M12,0 L64,0 L56,15 L18,15 L18,57 L48,57 L48,43 L30,43 L36,30 L64,30 L64,72 L8,72 L0,62 L0,12 Z"),  # G
        (673, "M10,0 L72,0 L64,15 L18,15 L18,29 L54,29 L48,42 L18,42 L18,57 L74,57 L82,72 L0,72 L0,12 Z"),  # E (bottom-right spur)
    ]

    wire_elems = []
    solid_elems = []
    for i, (gx, d) in enumerate(glyphs):
        w_begin = f"{0.06 * i:.2f}s"
        s_begin = f"{0.28 + 0.08 * i:.2f}s"
        # Wireframe pre-trace
        wire_elems.append(
            f'<g transform="translate({gx}, 40) skewX(-24)">'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="1.35" stroke-dasharray="340" stroke-dashoffset="340" opacity="0.9">'
            f'<animate attributeName="stroke-dashoffset" from="340" to="0" dur="0.45s" begin="{w_begin}" fill="freeze"/>'
            f'<animate attributeName="opacity" values="0.95;0.95;0" dur="0.7s" begin="{w_begin}" fill="freeze"/>'
            f'</path>'
            f'</g>'
        )
        # Solid fill with crisp digital horizontal slice-glitch snap
        solid_elems.append(
            f'<g transform="translate({gx}, 40) skewX(-24)">'
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0.4;1" dur="0.24s" begin="{s_begin}" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="-12,0; 9,0; -4,0; 0,0" dur="0.22s" begin="{s_begin}" fill="freeze"/>'
            f'<path d="{d}" fill="#ffffff" fill-rule="evenodd"/>'
            f'</g>'
            f'</g>'
        )

    # Pixel/fragment emergence blocks (0.0s - 0.85s)
    px_blocks = [
        (144, 48, 14, 5, "0.02s"), (174, 96, 18, 4, "0.06s"), (217, 62, 12, 5, "0.10s"),
        (259, 108, 22, 4, "0.14s"), (314, 44, 16, 5, "0.18s"), (369, 88, 20, 4, "0.22s"),
        (464, 52, 18, 5, "0.26s"), (524, 106, 24, 4, "0.30s"), (594, 58, 16, 5, "0.34s"),
        (664, 98, 22, 4, "0.38s"), (734, 64, 18, 5, "0.42s"), (499, 118, 34, 3, "0.52s"),
        (569, 34, 28, 3, "0.58s"), (649, 118, 38, 3, "0.64s"),
    ]
    pixel_svg = []
    for px, py, pw, ph, pb in px_blocks:
        pixel_svg.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#ffffff" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;1;0" dur="0.32s" begin="{pb}" fill="freeze"/>'
            f'</rect>'
        )

    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  <!-- Pixel fragment emergence -->
  {''.join(pixel_svg)}

  <!-- Wireframe outline pre-trace -->
  {''.join(wire_elems)}

  <!-- Solid vector lockup with digital slice glitch -->
  {''.join(solid_elems)}
</svg>
"""


def build_paypal_pill() -> str:
    w, h = 320, 68
    r = h / 2
    c_left, c_right = "#003087", "#009cde"
    return f"""<svg fill="none" viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <defs>
    <clipPath id="clip_paypal">
      <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r-1.5}"/>
    </clipPath>
    <linearGradient id="horiz_paypal" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c_left}" stop-opacity="0.92"/>
      <stop offset="48%" stop-color="#005ea6" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{c_right}" stop-opacity="0.92"/>
    </linearGradient>
    <linearGradient id="vertFade_paypal" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.92"/>
      <stop offset="32%" stop-color="#000000" stop-opacity="0.52"/>
      <stop offset="65%" stop-color="#000000" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.22"/>
    </linearGradient>
    <radialGradient id="btmGlow_paypal" cx="50%" cy="100%" r="75%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      <animate attributeName="cx" values="30%;70%;30%" dur="7s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
    <linearGradient id="rim_paypal" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="35%" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="75%" stop-color="#ffffff" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.92"/>
      <animate attributeName="x1" values="0%;45%;0%" dur="8s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;85%;0%" dur="8s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="topCaustic_paypal" cx="25%" cy="0%" r="70%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      <animate attributeName="cx" values="20%;80%;20%" dur="9s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#clip_paypal)">
    <rect width="{w}" height="{h}" fill="#000000"/>
    <rect width="{w}" height="{h}" fill="url(#horiz_paypal)"/>
    <rect width="{w}" height="{h}" fill="url(#vertFade_paypal)"/>
    <rect width="{w}" height="{h}" fill="url(#btmGlow_paypal)"/>
    <rect width="{w}" height="{h}" fill="url(#topCaustic_paypal)"/>
  </g>
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r-1.5}" fill="none" stroke="url(#rim_paypal)" stroke-width="1.5"/>

  <!-- PayPal double-P icon -->
  <svg x="22" y="20" width="26" height="28" viewBox="0 0 24 24">
    <path fill="#ffffff" d="M7.076 21.337H2.47a.641.641 0 0 1-.633-.74L4.944.901C5.026.382 5.474 0 5.998 0h7.46c2.57 0 4.578.543 5.69 1.81 1.01 1.15 1.304 2.42 1.012 4.287-.023.143-.047.288-.077.437-.983 5.05-4.349 6.797-8.647 6.797h-2.19c-.524 0-.968.382-1.05.9l-1.12 7.106z"/>
    <path fill="#7dd3fc" fill-opacity="0.9" d="M23.048 7.667c-.028.179-.06.362-.096.55-1.237 6.351-5.469 8.545-10.874 8.545H9.326c-.661 0-1.218.48-1.321 1.132L6.596 23.43a.56.56 0 0 0 .553.647h3.882c.46 0 .85-.334.922-.788l.038-.196.732-4.636.047-.256a.932.932 0 0 1 .921-.788h.58c3.76 0 6.705-1.528 7.565-5.946.36-1.847.174-3.388-.777-4.469a3.7 3.7 0 0 0-1.011-.331z"/>
  </svg>

  <!-- Label -->
  <text x="58" y="40" font-family="{FONT_SANS}" font-size="16" font-weight="600" letter-spacing="-0.2" fill="#f5f5f7" opacity="0">
    <animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="0.1s" fill="freeze"/>
    Support on PayPal
  </text>

  <!-- Arrow circle -->
  <circle cx="{w-34}" cy="{h/2}" r="20" fill="#ffffff"/>
  <path d="M{w-41} {h/2} H{w-27} M{w-32} {h/2-5.5} L{w-27} {h/2} L{w-32} {h/2+5.5}" stroke="{c_left}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <animateTransform attributeName="transform" type="translate" values="0,0; 3,0; 0,0" dur="2.8s" calcMode="spline" keySplines="{EASE};{EASE}" repeatCount="indefinite"/>
  </path>
</svg>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    local_json = sys.argv[1] if len(sys.argv) > 1 else None
    data = fetch_github_data(local_json)
    m = compute_metrics(data)

    outputs = {
        "night-edge-hero-v2.svg": build_title_svg(),
        "dynamic-island-v7.svg": build_dynamic_island(m),
        "widget-bio-v4.svg": build_bio_widget(),
        "widget-commits-v4.svg": build_counter_widget(m),
        "widget-rings-v4.svg": build_rings_widget(m),
        "widget-telemetry-v5.svg": build_telemetry_row(m),
        "widget-mesh-stack-v7.svg": build_stack_spotlight(),
        "link-elera-v6.svg": build_link_pill("Elera AI", "#ff5e3a", "#ffd166"),
        "link-linkedin-v6.svg": build_link_pill("LinkedIn", "#0a84ff", "#bf5af2"),
        "link-x-v6.svg": build_link_pill("X", "#30d158", "#64d2ff"),
        "link-paypal.svg": build_paypal_pill(),
    }

    for fname, svg in outputs.items():
        path = os.path.join(OUT_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {fname} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()

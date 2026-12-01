import html
import json
import math
import os
import urllib.request

USERNAME = "warumpas-ops"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

W = 820
TOP_H = 164
ROW_H = 32
NUM_ROWS = 10
BOT_H = 176
TOTAL_H = TOP_H + NUM_ROWS * ROW_H + BOT_H  # 660

STOPS = [
    (0.00, (2, 4, 11)),
    (0.30, (6, 12, 31)),
    (0.68, (11, 22, 54)),
    (1.00, (19, 34, 72)),
]

def sky_at(y_norm):
    y_norm = max(0.0, min(1.0, y_norm))
    for i in range(len(STOPS) - 1):
        t0, c0 = STOPS[i]
        t1, c1 = STOPS[i + 1]
        if t0 <= y_norm <= t1:
            k = (y_norm - t0) / (t1 - t0)
            r = round(c0[0] + (c1[0] - c0[0]) * k)
            g = round(c0[1] + (c1[1] - c0[1]) * k)
            b = round(c0[2] + (c1[2] - c0[2]) * k)
            return f"rgb({r},{g},{b})"
    return "rgb(19,34,72)"

APPS = [
    ("Gambit", "Interactive chess opening trainer with guided tactical arrows & drills", "https://github.com/warumpas-ops/gambit-bb10"),
    ("QCyberdeck", "Full Linux terminal cyberdeck with built-in SSH, Git & CRT phosphors", "https://github.com/warumpas-ops/qcyberdeck"),
    ("AnkiDroid", "Flashcard study app with full AnkiWeb media sync & OLED theme", "https://github.com/warumpas-ops/ankidroid-bb10"),
    ("MusicBB", "Minimalist Hi-Fi offline music player with Space Grotesk & vector controls", "https://github.com/warumpas-ops/musicbb"),
    ("PodBB", "Native podcast aggregator & player built for physical navigation", "https://github.com/warumpas-ops/podbb"),
    ("Orbit", "Minimalist focus & Pomodoro timer with tactile keyboard shortcuts", "https://github.com/warumpas-ops/Orbit"),
    ("NoteVault", "Minimalist monotone note-taking vault with SD sync & task details", "https://github.com/warumpas-ops/notevault-bb10"),
    ("BBType", "Physical keyboard typing speed & accuracy benchmark (Monkeytype client)", "https://github.com/warumpas-ops/bbtype"),
    ("Cosmos", "1-bit retro celestial smart alarm clock with planetary tracking", "https://github.com/warumpas-ops/cosmos-bb10"),
    ("GymBB", "Minimal workout & stretch tracker designed for single-hand logging", "https://github.com/warumpas-ops/gymbb"),
]

COLORS = {
    "Java": "#b07219",
    "JavaScript": "#f1e05a",
    "HTML": "#e34c26",
    "Python": "#3572A5",
    "CSS": "#563d7c",
    "TypeScript": "#3178c6",
    "Kotlin": "#A97BFF",
    "PowerShell": "#012456",
    "Shell": "#89e051",
    "C": "#555555",
    "C++": "#f34b7d",
}

def orbit_star_svg(sx, sy, warm=False, phase=0, s=2):
    core = "#fef3c7" if warm else "#f8fafc"
    arm = "rgba(251,191,36,0.78)" if warm else "rgba(203,213,225,0.78)"
    outer = "rgba(251,191,36,0.34)" if warm else "rgba(148,163,184,0.34)"
    delay = (phase % 5) * 0.45
    return (
        f'<g><rect x="{sx}" y="{sy}" width="{s}" height="{s}" fill="{core}"/>'
        f'<g style="animation:armPulse 2.2s ease-in-out {delay:.2f}s infinite;">'
        f'<rect x="{sx-s}" y="{sy}" width="{s}" height="{s}" fill="{arm}"/>'
        f'<rect x="{sx+s}" y="{sy}" width="{s}" height="{s}" fill="{arm}"/>'
        f'<rect x="{sx}" y="{sy-s}" width="{s}" height="{s}" fill="{arm}"/>'
        f'<rect x="{sx}" y="{sy+s}" width="{s}" height="{s}" fill="{arm}"/>'
        f'<rect x="{sx-2*s}" y="{sy}" width="{s}" height="{s}" fill="{outer}"/>'
        f'<rect x="{sx+2*s}" y="{sy}" width="{s}" height="{s}" fill="{outer}"/>'
        f'<rect x="{sx}" y="{sy-2*s}" width="{s}" height="{s}" fill="{outer}"/>'
        f'<rect x="{sx}" y="{sy+2*s}" width="{s}" height="{s}" fill="{outer}"/>'
        f'</g></g>'
    )

def generate_starfield_for_band(y0, y1):
    """Deterministic stars spread evenly across the entire 820x660 sky, sliced to [y0, y1)."""
    out = []
    # 240 fine distant stars across full sky
    for i in range(240):
        sx = (i * 173 + 19) % (W - 12) + 6
        sy = (i * 109 + 11) % (TOTAL_H - 24) + 8
        if y0 <= sy < y1:
            if 32 <= sx <= 600 and 45 <= sy <= 145:
                continue
            ly = sy - y0
            op = 0.28 + (i % 4) * 0.14
            col = "#fef3c7" if (i % 7 == 0) else "#cbd5e1"
            cls = "d1" if i % 2 == 0 else "d2"
            out.append(f'<rect x="{sx}" y="{ly}" width="1.6" height="1.6" fill="{col}" opacity="{op:.2f}" class="{cls}"/>')
    # 60 Orbit cross-sparkle stars across top, side margins, and bottom
    for i in range(60):
        sx = (i * 197 + 31) % (W - 24) + 12
        sy = (i * 131 + 17) % (TOTAL_H - 36) + 12
        if 645 <= sx <= 785 and 10 <= sy <= 150:
            continue
        if 32 <= sx <= 600 and 45 <= sy <= 145:
            continue
        if y0 <= sy < y1:
            if 32 <= sx <= 600 and 45 <= sy <= 145:
                continue
            ly = sy - y0
            if 164 <= sy < 484 and 44 <= sx <= 776:
                out.append(f'<rect x="{sx}" y="{ly}" width="1.5" height="1.5" fill="#94a3b8" opacity="0.25"/>')
            else:
                out.append(orbit_star_svg(sx, ly, warm=(i % 3 == 0), phase=i, s=2))
    return "\n  ".join(out)

def generate_top():
    GRID = 36
    moon_grid = [[0] * GRID for _ in range(GRID)]
    cx, cy, r = 17.5, 17.5, 14.5
    craters = [
        (0.0, 7.0, 2.8, 0), (-5.0, -1.0, 2.3, 0), (-8.5, -2.0, 1.4, 0), (-2.0, -10.5, 1.7, 0),
        (5.5, 7.5, 1.6, 0), (-9.5, 5.0, 1.5, 0), (7.0, -8.0, 1.3, 0), (-1.0, 1.0, 1.5, 0),
        (4.5, -4.0, 4.2, 1), (6.5, 1.5, 3.8, 1), (10.0, -2.5, 2.2, 1), (-6.5, -6.5, 3.5, 1),
        (-11.0, 2.0, 2.0, 1), (2.0, -8.0, 2.5, 1)
    ]
    MOON_COLORS = {1:'#EBEBF0',2:'#FFFFFF',3:'#A5A5AF',4:'#5F5F69',5:'#32323A',6:'#B9B9C3',7:'#9696A0'}
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r: continue
            dist = math.sqrt(d2)
            t, hit = 1, False
            for c in craters:
                if c[3] == 0:
                    cdx, cdy = x - (cx + c[0]), y - (cy + c[1])
                    cd = math.sqrt(cdx * cdx + cdy * cdy)
                    if cd <= c[2] * 0.65: t, hit = 5, True; break
                    elif cd <= c[2]: t, hit = 4, True; break
                    elif cd <= c[2] + 0.9: t, hit = (2 if cdx + cdy < 0 else 3), True; break
            if not hit:
                for c in craters:
                    if c[3] == 1:
                        cdx, cdy = x - (cx + c[0]), y - (cy + c[1])
                        cd = math.sqrt(cdx * cdx + cdy * cdy)
                        if cd <= c[2] * 0.7: t, hit = (7 if (x + y) % 2 == 0 else 6), True; break
                        elif cd <= c[2]: t, hit = 6, True; break
            if not hit and dist >= r - 0.9: t = 3
            moon_grid[y][x] = t

    mx, my, ps = 652, 18, 3.5
    moon_rects = []
    for y in range(GRID):
        for x in range(GRID):
            tp = moon_grid[y][x]
            if tp:
                moon_rects.append(f'    <rect x="{mx + x*ps:.1f}" y="{my + y*ps:.1f}" width="{ps}" height="{ps}" fill="{MOON_COLORS[tp]}"/>')

    stars_top = generate_starfield_for_band(0, TOP_H)
    svg = f'''<svg width="{W}" height="{TOP_H}" viewBox="0 0 {W} {TOP_H}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skyTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky_at(0)}"/>
      <stop offset="100%" stop-color="{sky_at(TOP_H / TOTAL_H)}"/>
    </linearGradient>
    <radialGradient id="nebTop" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.14"/>
      <stop offset="55%" stop-color="#38bdf8" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="#060c1f" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e2e8f0" stop-opacity="0.25"/>
      <stop offset="42%" stop-color="#94a3b8" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#060c1f" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="shGrad" x1="0" y1="0" x2="1" y2="0.35">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="70%" stop-color="#bae6fd" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.9"/>
    </linearGradient>
    <style>
      @keyframes bob {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes armPulse {{ 0%,30%,100% {{ opacity: 0.1; }} 55%,75% {{ opacity: 1; }} }}
      @keyframes dustA {{ 0%,100% {{ opacity: 0.25; }} 50% {{ opacity: 0.7; }} }}
      @keyframes dustB {{ 0%,100% {{ opacity: 0.65; }} 50% {{ opacity: 0.2; }} }}
      @keyframes sh {{ 0% {{ transform: translate(0,0); opacity: 0; }} 8% {{ opacity: 0.9; }} 30% {{ transform: translate(170px,60px); opacity: 0; }} 100% {{ transform: translate(170px,60px); opacity: 0; }} }}
      .bob {{ animation: bob 2.4s ease-in-out infinite; }}
      .d1 {{ animation: dustA 3.1s ease-in-out infinite; }}
      .d2 {{ animation: dustB 4.2s ease-in-out infinite; }}
      .sh {{ animation: sh 6.2s ease-in-out infinite; }}
    </style>
  </defs>
  <rect width="{W}" height="{TOP_H}" fill="url(#skyTop)"/>
  <ellipse cx="260" cy="80" rx="280" ry="90" fill="url(#nebTop)"/>
  {stars_top}
  <g class="sh"><line x1="160" y1="20" x2="230" y2="45" stroke="url(#shGrad)" stroke-width="1.6" stroke-linecap="round"/></g>
  <g class="bob">
    <circle cx="715" cy="81" r="145" fill="url(#mGlow)"/>
{chr(10).join(moon_rects)}
  </g>
  <text x="40" y="72" fill="#F8FAFC" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="22" font-weight="700">THE BLACKBERRY 10 RENAISSANCE SUITE</text>
  <text x="40" y="98" fill="#94A3B8" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12.5">Standalone, physical-keyboard-first apps for Q5 · Q10 · Classic Q20 · Passport</text>
  <rect x="40" y="114" width="256" height="22" rx="4" fill="#0f172a" fill-opacity="0.72" stroke="#334155"/>
  <text x="50" y="129" fill="#E2E8F0" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11">10 APPS · API 18 · CLICK ANY ROW</text>
  <path d="M 40 {TOP_H} L 40 154 L {W-40} 154 L {W-40} {TOP_H}" fill="#070c1b" fill-opacity="0.62" stroke="#334155" stroke-width="1"/>
</svg>
'''
    with open(os.path.join(ASSETS_DIR, "banner_top.svg"), "w", encoding="utf-8") as f:
        f.write(svg)

def generate_rows():
    for i, (name, desc, _) in enumerate(APPS):
        y0 = TOP_H + i * ROW_H
        y1 = y0 + ROW_H
        stars_row = generate_starfield_for_band(y0, y1)
        divider = f'<line x1="52" y1="0.5" x2="{W-52}" y2="0.5" stroke="#1e293b" stroke-opacity="0.85"/>' if i > 0 else ""
        svg = f'''<svg width="{W}" height="{ROW_H}" viewBox="0 0 {W} {ROW_H}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skyR{i}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky_at(y0 / TOTAL_H)}"/>
      <stop offset="100%" stop-color="{sky_at(y1 / TOTAL_H)}"/>
    </linearGradient>
    <style>
      @keyframes armPulse {{ 0%,30%,100% {{ opacity: 0.1; }} 55%,75% {{ opacity: 1; }} }}
      @keyframes dustA {{ 0%,100% {{ opacity: 0.25; }} 50% {{ opacity: 0.7; }} }}
      @keyframes dustB {{ 0%,100% {{ opacity: 0.65; }} 50% {{ opacity: 0.2; }} }}
      .d1 {{ animation: dustA 3.1s ease-in-out infinite; }}
      .d2 {{ animation: dustB 4.2s ease-in-out infinite; }}
    </style>
  </defs>
  <rect width="{W}" height="{ROW_H}" fill="url(#skyR{i})"/>
  {stars_row}
  <rect x="40" y="0" width="{W-80}" height="{ROW_H}" fill="#070c1b" fill-opacity="0.62"/>
  <line x1="40.5" y1="0" x2="40.5" y2="{ROW_H}" stroke="#334155"/>
  <line x1="{W-40.5}" y1="0" x2="{W-40.5}" y2="{ROW_H}" stroke="#334155"/>
  {divider}
  <text x="56" y="20" fill="#93C5FD" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="12" font-weight="700">{html.escape(name)}</text>
  <text x="175" y="20" fill="#CBD5E1" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5">{html.escape(desc)}</text>
  <text x="{W-68}" y="20" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11">↗</text>
</svg>
'''
        with open(os.path.join(ASSETS_DIR, f"app_{i}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)

def fetch_langs():
    try:
        def gh_get(url):
            req = urllib.request.Request(url)
            req.add_header("Accept", "application/vnd.github+json")
            if TOKEN:
                req.add_header("Authorization", f"Bearer {TOKEN}")
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
        totals = {}
        for r in repos:
            if r.get("fork"): continue
            for k, v in gh_get(r["languages_url"]).items():
                totals[k] = totals.get(k, 0) + int(v)
        total_b = sum(totals.values()) or 1
        top6 = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:6]
        return [(n, round((b / total_b) * 100, 1), COLORS.get(n, "#8b949e")) for n, b in top6]
    except Exception:
        return [
            ("Java", 59.9, "#b07219"), ("JavaScript", 10.6, "#f1e05a"), ("HTML", 10.4, "#e34c26"),
            ("Python", 9.1, "#3572A5"), ("CSS", 5.3, "#563d7c"), ("TypeScript", 3.2, "#3178c6")
        ]

def generate_bottom():
    langs = fetch_langs()
    y0 = TOP_H + NUM_ROWS * ROW_H
    stars_bot = generate_starfield_for_band(y0, TOTAL_H)

    bx, bw = 200.0, 420.0
    bar_rects = []
    for _, pct, col in langs:
        w = (pct / 100.0) * bw
        bar_rects.append(f'<rect x="{bx:.1f}" y="62" width="{w:.1f}" height="7" fill="{col}"/>')
        bx += w
    rem = max(0.0, 200.0 + bw - bx)
    if rem > 0:
        bar_rects.append(f'<rect x="{bx:.1f}" y="62" width="{rem:.1f}" height="7" fill="#64748b"/>')

    legend = []
    for idx, (name, pct, col) in enumerate(langs):
        x = 180 + (24 if idx % 2 == 0 else 240)
        y = 92 + (idx // 2) * 22
        legend.append(f'<rect x="{x-4}" y="{y-8}" width="8" height="8" fill="{col}"/>')
        legend.append(f'<text x="{x+10}" y="{y}" fill="#F1F5F9" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5">{name} <tspan fill="#94A3B8">{pct}%</tspan></text>')

    svg = f'''<svg width="{W}" height="{BOT_H}" viewBox="0 0 {W} {BOT_H}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skyBot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky_at(y0 / TOTAL_H)}"/>
      <stop offset="100%" stop-color="{sky_at(1.0)}"/>
    </linearGradient>
    <style>
      @keyframes armPulse {{ 0%,30%,100% {{ opacity: 0.1; }} 55%,75% {{ opacity: 1; }} }}
      @keyframes dustA {{ 0%,100% {{ opacity: 0.25; }} 50% {{ opacity: 0.7; }} }}
      @keyframes dustB {{ 0%,100% {{ opacity: 0.65; }} 50% {{ opacity: 0.2; }} }}
      .d1 {{ animation: dustA 3.1s ease-in-out infinite; }}
      .d2 {{ animation: dustB 4.2s ease-in-out infinite; }}
    </style>
  </defs>
  <rect width="{W}" height="{BOT_H}" fill="url(#skyBot)"/>
  {stars_bot}
  <path d="M 40 0 L 40 10 L {W-40} 10 L {W-40} 0" fill="#070c1b" fill-opacity="0.62" stroke="#334155" stroke-width="1"/>
  <path d="M0 {BOT_H} L0 144 Q200 128 410 146 T{W} 138 L{W} {BOT_H} Z" fill="#081022"/>
  <path d="M0 {BOT_H} L0 158 Q220 148 450 162 T{W} 154 L{W} {BOT_H} Z" fill="#03060e"/>
  <rect x="180" y="26" width="460" height="132" rx="4" fill="#050918" fill-opacity="0.82" stroke="#334155"/>
  <text x="200" y="50" fill="#F8FAFC" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13" font-weight="700">MOST USED LANGUAGES</text>
  <clipPath id="barClipBot"><rect x="200" y="62" width="420" height="7" rx="3.5"/></clipPath>
  <g clip-path="url(#barClipBot)">{"".join(bar_rects)}</g>
  {"".join(legend)}
</svg>
'''
    with open(os.path.join(ASSETS_DIR, "banner_bottom.svg"), "w", encoding="utf-8") as f:
        f.write(svg)

if __name__ == "__main__":
    if os.environ.get("ONLY_BOTTOM") == "1":
        generate_bottom()
    else:
        generate_top()
        generate_rows()
        generate_bottom()
    print("Generated starry sky SVG slices in assets/")

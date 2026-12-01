import json
import os
import urllib.request

USERNAME = "warumpas-ops"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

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
    if r.get("fork"):
        continue
    langs = gh_get(r["languages_url"])
    for k, v in langs.items():
        totals[k] = totals.get(k, 0) + int(v)

total_bytes = sum(totals.values()) or 1
sorted_langs = sorted(totals.items(), key=lambda x: x[1], reverse=True)
top6 = sorted_langs[:6]
other_bytes = sum(v for _, v in sorted_langs[6:])

bar_x = 24.0
bar_w = 412.0
bars = []
cur_x = bar_x
for name, b in top6:
    w = (b / total_bytes) * bar_w
    color = COLORS.get(name, "#8b949e")
    bars.append(f'    <rect x="{cur_x:.1f}" y="50" width="{w:.1f}" height="8" fill="{color}"/>')
    cur_x += w
if other_bytes > 0:
    w = max(0.0, (bar_x + bar_w) - cur_x)
    bars.append(f'    <rect x="{cur_x:.1f}" y="50" width="{w:.1f}" height="8" fill="#8b949e"/>')

legend = []
for idx, (name, b) in enumerate(top6):
    pct = round((b / total_bytes) * 100, 1)
    color = COLORS.get(name, "#8b949e")
    col = idx % 2
    row = idx // 2
    cx = 30 if col == 0 else 240
    cy = 86 + row * 28
    legend.append(
        f'  <circle cx="{cx}" cy="{cy}" r="5" fill="{color}"/>\n'
        f'  <text x="{cx + 12}" y="{cy + 4}" fill="#e6edf3" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="13">{name} <tspan fill="#8b949e">{pct}%</tspan></text>'
    )

svg = f"""<svg width="460" height="175" viewBox="0 0 460 175" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="0.5" y="0.5" width="459" height="174" rx="6" fill="#0d1117" stroke="#30363d"/>
  <text x="24" y="34" fill="#e6edf3" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="16" font-weight="600">Most Used Languages</text>
  <clipPath id="bar-clip">
    <rect x="24" y="50" width="412" height="8" rx="4"/>
  </clipPath>
  <g clip-path="url(#bar-clip)">
{chr(10).join(bars)}
  </g>
{chr(10).join(legend)}
</svg>
"""

with open("langs.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("Updated langs.svg")

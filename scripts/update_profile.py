#!/usr/bin/env python3
import html
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USER = os.environ.get("PROFILE_USER", "Makuro321")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

MONO = "Consolas, 'SFMono-Regular', 'Liberation Mono', Menlo, monospace"
SANS = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

BG_A, BG_B = "#0C192B", "#08111E"
PANEL = "#101F31"
BORDER = "#2B465D"
MINT = "#5FF5C8"
CYAN = "#5CC8FF"
LAV = "#A89CFF"
AMBER = "#FFD166"
TEXT = "#F2FBFF"
MUTED = "#97B3C8"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        description
        url
        stargazerCount
        forkCount
        isArchived
        pushedAt
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def fetch_data():
    if not TOKEN:
        raise SystemExit("GH_TOKEN or GITHUB_TOKEN is required")
    payload = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "john-profile-card-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GraphQL error: {body.get('errors')}")
    return body["data"]["user"]


def esc(value):
    return html.escape(str(value), quote=True)


def normalize_lang(name):
    return "Lua / Luau" if name in ("Lua", "Luau") else name


LANG_COLORS = {
    "Python": "#FFD166",
    "Lua / Luau": "#6ED8FF",
    "JavaScript": "#F7DF1E",
    "TypeScript": "#5CC8FF",
    "HTML": "#FF7A59",
    "CSS": "#5CC8FF",
    "Shell": "#8FE388",
    "C++": "#F472B6",
    "C#": "#A89CFF",
    "Jupyter Notebook": "#F58C2A",
}


def svg_doc(width, height, title, body, defs_extra=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop stop-color="{BG_A}"/>
      <stop offset="1" stop-color="{BG_B}"/>
    </linearGradient>
    <linearGradient id="accentBar" x1="0" y1="0" x2="1" y2="0">
      <stop stop-color="{MINT}"/>
      <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0H0V24" stroke="#7AA2BF" stroke-opacity="0.05"/>
    </pattern>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    {defs_extra}
  </defs>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#bg)" stroke="{BORDER}"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#grid)"/>
  <rect x="1" y="1" width="{width - 2}" height="3" rx="1.5" fill="url(#accentBar)"/>
  {body}
</svg>
'''


def panel_shell_label(label, right_text):
    return f'''<g font-family="{MONO}" font-size="12" letter-spacing="1.8">
    <rect x="22" y="21" width="7" height="7" rx="2" fill="{MINT}"/>
    <text x="38" y="29" fill="{MINT}" font-weight="700">{esc(label)}</text>
    <text x="538" y="29" text-anchor="end" fill="{MUTED}" letter-spacing="1">{esc(right_text)}</text>
  </g>
  <line x1="22" y1="44" x2="538" y2="44" stroke="{BORDER}"/>'''


def build_stats(user):
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    repos = user["repositories"]["nodes"]
    repo_count = user["repositories"]["totalCount"] or len(repos)
    since = int(user["createdAt"][:4])
    lang_names = {
        normalize_lang(e["node"]["name"])
        for r in repos
        for e in r["languages"]["edges"]
        if e["size"] > 0
    }

    body = panel_shell_label("GITHUB TELEMETRY", "SYNCED VIA ACTIONS")
    # Dial
    body += f'''
  <g>
    <circle cx="128" cy="168" r="70" stroke="#183249" stroke-width="12"/>
    <g filter="url(#glow)">
      <circle cx="128" cy="168" r="70" stroke="{MINT}" stroke-width="12" stroke-linecap="round" stroke-dasharray="330 440" transform="rotate(-110 128 168)"/>
      <animateTransform attributeName="transform" type="rotate" from="0 128 168" to="360 128 168" dur="22s" repeatCount="indefinite"/>
    </g>
    <circle cx="128" cy="168" r="51" fill="{PANEL}" stroke="{BORDER}"/>
    <text x="128" y="167" text-anchor="middle" font-family="{SANS}" font-size="34" font-weight="800" fill="{TEXT}">{repo_count}</text>
    <text x="128" y="191" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{MUTED}">PUBLIC REPOS</text>
  </g>'''

    metrics = [
        (f"{cc['totalCommitContributions']}", "COMMITS · 1Y", MINT),
        (f"{cal['totalContributions']}", "CONTRIBUTIONS", CYAN),
        (f"{cc['totalPullRequestContributions']}", "PULL REQUESTS", LAV),
        (str(since), "ON GITHUB SINCE", AMBER),
    ]
    positions = [(236, 60), (396, 60), (236, 174), (396, 174)]
    for (value, label, color), (x, y) in zip(metrics, positions):
        body += f'''
  <g>
    <rect x="{x}" y="{y}" width="142" height="98" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
    <rect x="{x + 14}" y="{y + 14}" width="22" height="3" rx="1.5" fill="{color}"/>
    <text x="{x + 14}" y="{y + 58}" font-family="{SANS}" font-size="28" font-weight="800" fill="{TEXT}">{esc(value)}</text>
    <text x="{x + 14}" y="{y + 82}" font-family="{MONO}" font-size="10" letter-spacing="0.4" fill="{MUTED}">{esc(label)}</text>
  </g>'''

    body += f'''<text x="128" y="278" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.4" fill="{MINT}">STATUS: BUILDING</text>'''
    return svg_doc(560, 300, f"{USER} GitHub statistics", body)


def collect_languages(repos):
    sizes = {}
    colors = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            lname = normalize_lang(e["node"]["name"])
            sizes[lname] = sizes.get(lname, 0) + e["size"]
            colors[lname] = LANG_COLORS.get(lname) or e["node"].get("color") or CYAN
    ranked = sorted(sizes.items(), key=lambda kv: kv[1], reverse=True)
    if not ranked:
        return [("Public Repos", 1, MINT)]
    top = ranked[:5]
    remainder = sum(v for _, v in ranked[5:])
    items = [(k, v, colors.get(k, CYAN)) for k, v in top]
    if remainder > 0:
        items.append(("Other", remainder, MUTED))
    return items


def build_languages(user, items):
    total = sum(v for _, v, _ in items) or 1
    body = panel_shell_label("REPO LANGUAGES", "GITHUB LINGUIST")

    # Donut chart via pathLength=100
    cx, cy, r = 130, 164, 72
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#183249" stroke-width="24"/>'
    offset = 0.0
    for name, val, color in items:
        pct = val / total * 100.0
        dash = max(pct - 1.6, 0.8)
        body += f'''
    <circle cx="{cx}" cy="{cy}" r="{r}" pathLength="100" stroke="{color}" stroke-width="24" stroke-linecap="butt"
      stroke-dasharray="0 100" stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {cx} {cy})">
      <animate attributeName="stroke-dasharray" from="0 100" to="{dash:.2f} {100 - dash:.2f}" dur="1.1s" fill="freeze"/>
    </circle>'''
        offset += pct

    repo_total = user["repositories"]["totalCount"] or len(user["repositories"]["nodes"])
    body += f'''
  <text x="{cx}" y="{cy - 2}" text-anchor="middle" font-family="{SANS}" font-size="32" font-weight="800" fill="{TEXT}">{len(items)}</text>
  <text x="{cx}" y="{cy + 20}" text-anchor="middle" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{MUTED}">LANGS</text>'''

    y = 72
    for name, val, color in items:
        pct = val / total * 100.0
        body += f'''
  <g>
    <circle cx="248" cy="{y + 4}" r="5" fill="{color}"/>
    <text x="262" y="{y + 9}" font-family="{SANS}" font-size="15" font-weight="700" fill="{TEXT}">{esc(name)}</text>
    <text x="532" y="{y + 9}" text-anchor="end" font-family="{MONO}" font-size="14" font-weight="700" fill="{MUTED}">{pct:.1f}%</text>
    <rect x="262" y="{y + 18}" width="270" height="5" rx="2.5" fill="#183249"/>
    <rect x="262" y="{y + 18}" width="{max(pct / 100 * 270, 4):.1f}" height="5" rx="2.5" fill="{color}"/>
  </g>'''
        y += 37

    body += f'<text x="22" y="286" font-family="{MONO}" font-size="10.5" letter-spacing="0.6" fill="{MUTED}">Measured from {repo_total} public non-fork repos · Auto-updated daily</text>'
    return svg_doc(560, 300, f"{USER} repository languages", body)


def level_color(count, light=False):
    if light:
        if count == 0:
            return "#E3EDF3"
        if count == 1:
            return "#ADF2DA"
        if count == 2:
            return "#68DFBE"
        if count == 3:
            return "#2FC298"
        return "#159A76"
    if count == 0:
        return "#132639"
    if count == 1:
        return "#15594F"
    if count == 2:
        return "#1F917B"
    if count == 3:
        return "#41CFA8"
    return "#83F8D7"


def build_snake(user, light=False):
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-40:]
    cols = len(weeks)
    pitch = 21
    cell = 15
    pad_x = 24
    top = 54
    width = pad_x * 2 + cols * pitch - (pitch - cell)
    height = 236

    bg_a, bg_b = ("#F8FBFD", "#EFF6FA") if light else (BG_A, BG_B)
    border_c = "#D3E3ED" if light else BORDER
    text_c = "#14293C" if light else TEXT
    muted_c = "#4E6B82" if light else MUTED
    panel_c = "#FFFFFF" if light else PANEL

    centers = []
    cells_svg = []
    for c, week in enumerate(weeks):
        days = {d["date"]: d["contributionCount"] for d in week["contributionDays"]}
        # map by weekday position in list (0..6)
        col_centers = []
        for row, d in enumerate(week["contributionDays"]):
            x = pad_x + c * pitch
            y = top + row * pitch
            count = d["contributionCount"]
            cells_svg.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3.5" fill="{level_color(count, light)}"/>')
            col_centers.append((x + cell / 2, y + cell / 2))
        if c % 2 == 1:
            col_centers.reverse()
        centers.extend(col_centers)

    path_d = f"M {centers[0][0]:.1f} {centers[0][1]:.1f} " + " ".join(f"L {px:.1f} {py:.1f}" for px, py in centers[1:])

    body = f'''<g font-family="{MONO}" font-size="11.5" letter-spacing="1.6">
    <rect x="22" y="19" width="7" height="7" rx="2" fill="{MINT}"/>
    <text x="38" y="27" fill="{'#0E8F6B' if light else MINT}" font-weight="700">CONTRIBUTION SNAKE</text>
    <text x="{width - 22}" y="27" text-anchor="end" fill="{muted_c}" letter-spacing="1">{user["contributionsCollection"]["contributionCalendar"]["totalContributions"]} CONTRIBUTIONS IN THE LAST YEAR</text>
  </g>
  <line x1="22" y1="39" x2="{width - 22}" y2="39" stroke="{border_c}"/>
  {''.join(cells_svg)}
  <path id="snakeRoute" d="{path_d}" fill="none" stroke="none"/>
  <g filter="url(#glow)">'''

    n = 11
    dur = 34
    step_s = 0.052
    colors = [MINT, "#55ECBE", "#4CE3B4", "#43DAAB", "#3CD1A2", "#34C899", "#2DBF90", "#28B688", "#25AD80", "#23A379", "#219772"]
    for i in range(n - 1, -1, -1):
        r = 7.6 if i == 0 else max(4.2, 6.2 - i * 0.18)
        fill = "#A5FFE6" if (not light and i == 0) else colors[i]
        body += f'''
    <circle r="{r:.2f}" fill="{fill}">
      <animateMotion dur="{dur}s" begin="{-i * step_s:.3f}s" repeatCount="indefinite" rotate="auto">
        <mpath href="#snakeRoute"/>
      </animateMotion>
    </circle>'''
    body += "\n  </g>"

    defs = f'''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop stop-color="{bg_a}"/>
      <stop offset="1" stop-color="{bg_b}"/>
    </linearGradient>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="Contribution snake animation for {esc(USER)}">
  <title>Contribution snake animation for {esc(USER)}</title>
  <defs>
    {defs}
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0H0V24" stroke="{'#94AFC3' if light else '#7AA2BF'}" stroke-opacity="0.06"/>
    </pattern>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#bg)" stroke="{border_c}"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#grid)"/>
  {body}
</svg>
'''


def wrap_text(text, max_chars=50, max_lines=2):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if len(trial) <= max_chars or not current:
            current = trial
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    used = " ".join(lines)
    remainder = text[len(used):].strip()
    if remainder and lines:
        last = lines[-1]
        while len(last) > max_chars - 3 and last:
            last = last[:-1]
        lines[-1] = last.rstrip() + "..."
    return lines


def pick_projects(repos):
    by_name = {r["name"]: r for r in repos}
    chosen, used = [], set()

    def add(r):
        if r and r["name"] not in used and not r["isArchived"] and r["name"] != USER:
            chosen.append(r)
            used.add(r["name"])

    for preferred in ("Sdl-bot", "Makuro-HubV1.00", "Makuro321-github.io", "Makuro-Hub"):
        add(by_name.get(preferred))

    rest = sorted(
        [r for r in repos if r["name"] not in used and r["name"] != USER and not r["isArchived"]],
        key=lambda r: (bool(r["languages"]["edges"] or r["description"]), r["pushedAt"]),
        reverse=True,
    )
    for r in rest:
        low = r["name"].lower()
        if "hack" in low or low == "dos":
            continue
        add(r)
        if len(chosen) == 4:
            break
    return chosen[:4]


def build_project_card(repo, index):
    langs = [(e["size"], normalize_lang(e["node"]["name"])) for e in repo["languages"]["edges"] if e["size"] > 0]
    langs.sort(reverse=True)
    if langs:
        lang = langs[0][1]
    elif "roblox" in (repo["description"] or "").lower():
        lang = "Lua / Luau"
    else:
        lang = "Repository"
    color = LANG_COLORS.get(lang, MINT if lang == "Repository" else CYAN)

    desc = (repo["description"] or "").strip() or "Open repository on GitHub to explore the code."
    lines = wrap_text(desc, max_chars=48, max_lines=2)

    name = repo["name"]
    while len(name) > 30:
        name = name[:-4] + "..."

    body = f'''<g font-family="{MONO}" font-size="10.5" letter-spacing="1.5">
    <text x="22" y="29" fill="{MUTED}">PROJECT 0{index}</text>
    <rect x="496" y="16" width="72" height="20" rx="10" fill="#122F2B"/>
    <circle cx="508" cy="26" r="3" fill="{MINT}"/>
    <text x="518" y="30" fill="{MINT}" font-size="9.5" letter-spacing="1">PUBLIC</text>
  </g>
  <path d="M24 49H40L45 54H58V68H24Z" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"/>
  <text x="70" y="67" font-family="{SANS}" font-size="21" font-weight="800" fill="{TEXT}">{esc(name)}</text>
  <text x="22" y="98" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{esc(lines[0])}</text>
  {f'<text x="22" y="117" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{esc(lines[1])}</text>' if len(lines) > 1 else ''}
  <circle cx="28" cy="138" r="5" fill="{color}"/>
  <text x="41" y="143" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{TEXT}">{esc(lang)}</text>'''

    stars = repo["stargazerCount"]
    star_svg = ""
    if stars:
        star_svg = f'''<path d="M476 133L478.4 138.8L484.6 139.3L479.8 143.5L481.3 149.6L476 146.4L470.7 149.6L472.2 143.5L467.4 139.3L473.6 138.8Z" fill="{AMBER}"/>
  <text x="491" y="146" font-family="{MONO}" font-size="12" fill="{MUTED}">{stars}</text>'''
    else:
        star_svg = f'<text x="568" y="145" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{MINT}">VIEW REPO →</text>'
    body += star_svg
    return svg_doc(590, 164, f"Repository {repo['name']}", body)


def main():
    user = fetch_data()
    repos = user["repositories"]["nodes"]
    lang_items = collect_languages(repos)

    outputs = {
        "stats-card.svg": build_stats(user),
        "languages-card.svg": build_languages(user, lang_items),
        "snake-dark.svg": build_snake(user, light=False),
        "snake-light.svg": build_snake(user, light=True),
    }
    for i, repo in enumerate(pick_projects(repos), start=1):
        outputs[f"project-{i}.svg"] = build_project_card(repo, i)

    ASSETS.mkdir(parents=True, exist_ok=True)
    for filename, content in outputs.items():
        (ASSETS / filename).write_text(content, encoding="utf-8")
        print(f"wrote assets/{filename} ({len(content)} bytes)")


if __name__ == "__main__":
    main()

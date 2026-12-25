import json
import math
import os
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

LOGIN = "jxhnch"
OUT = Path(__file__).resolve().parent.parent / "assets"
MONO = "ui-monospace,SFMono-Regular,Consolas,Menlo,monospace"
COPPER = "#e07a5f"
BG = "#0b0b0d"
QUERY = """query($login:String!){user(login:$login){
name location createdAt followers{totalCount}
repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{
stargazerCount languages(first:20){edges{size node{name}}}}}
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"""


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": LOGIN},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise SystemExit(payload["errors"])
    return payload["data"]["user"]


def svg(width, height, label, style, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{escape(label)}"><style>{style}</style>{body}</svg>'
    )


def typing(phrases):
    size, char = 24, 14
    longest = max(map(len, phrases))
    width, height = longest * char + 24, 46
    steps = []
    for index, phrase in enumerate(phrases):
        length = len(phrase)
        steps += [(index, n) for n in range(length + 1)]
        steps += [(index, length)] * 26
        steps += [(index, n) for n in range(length, -1, -2)]
    duration = len(steps) * 0.07
    body = ""
    centre = width / 2
    cursor = []
    for index, n in steps:
        cursor.append(centre - len(phrases[index]) * char / 2 + n * char + 2)
    for index, phrase in enumerate(phrases):
        start = centre - len(phrase) * char / 2
        values = ";".join(str(n * char if i == index else 0) for i, n in steps)
        body += (
            f'<clipPath id="c{index}"><rect x="{start}" y="0" height="{height}" width="0">'
            f'<animate attributeName="width" calcMode="discrete" dur="{duration:.2f}s" repeatCount="indefinite" values="{values}"/></rect></clipPath>'
            f'<text x="{start}" y="31" textLength="{len(phrase) * char}" clip-path="url(#c{index})">{escape(phrase)}</text>'
        )
    body += (
        f'<rect y="10" width="3" height="27" fill="{COPPER}"><animate attributeName="x" calcMode="discrete" '
        f'dur="{duration:.2f}s" repeatCount="indefinite" values="{";".join(map(str, cursor))}"/></rect>'
    )
    style = f"text{{font:600 {size}px {MONO};fill:{COPPER}}}"
    return svg(width, height, ", ".join(phrases), style, body)


def cross_frames(count=28, cols=42, rows=21):
    points = []
    step = 0.045
    arm, reach, depth = 0.32, 1.0, 0.3
    inside = lambda x, y: (abs(x) <= arm and abs(y) <= reach) or (abs(y) <= arm and abs(x) <= reach)
    grid = [i * step for i in range(-23, 24)]
    for x in grid:
        for y in grid:
            if not inside(x, y):
                continue
            points += [(x, y, depth, 0, 0, 1), (x, y, -depth, 0, 0, -1)]
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not inside(x + nx * step, y + ny * step):
                    points += [(x, y, z * depth / 6, nx, ny, 0) for z in range(-6, 7)]
    ramp = ".:-=+*#%@"
    frames = []
    for frame in range(count):
        angle = math.pi * frame / count
        c, s = math.cos(angle), math.sin(angle)
        buffer = [[" "] * cols for _ in range(rows)]
        zbuffer = [[-9.0] * cols for _ in range(rows)]
        for x, y, z, nx, ny, nz in points:
            px, pz = x * c + z * s, -x * s + z * c
            mx, mz = nx * c + nz * s, -nx * s + nz * c
            if mz < -0.01:
                continue
            scale = 4 / (4 - pz)
            col = int(cols / 2 + px * scale * 17)
            row = int(rows / 2 - y * scale * 8.6)
            if 0 <= col < cols and 0 <= row < rows and pz > zbuffer[row][col]:
                zbuffer[row][col] = pz
                light = max(0, 0.45 * mx + 0.5 * ny + 0.74 * mz)
                buffer[row][col] = ramp[min(8, int(1 + (light / 0.87) ** 3 * 7.5))]
        frames.append(["".join(line) for line in buffer])
    return frames


def terminal(user, stars, languages):
    width, height = 850, 420
    frames = cross_frames()
    duration = 3.6
    share = 100 / len(frames)
    style = (
        f"text{{font:14px {MONO};fill:#d6d3d1;white-space:pre}}.a{{font-size:12px;fill:{COPPER}}}"
        f".k{{fill:{COPPER};font-weight:700}}.d{{fill:#78716c}}.h{{font-size:17px;font-weight:700;fill:#fff}}"
        f".f{{opacity:0;animation:f {duration}s step-end infinite}}@keyframes f{{0%{{opacity:1}}{share:.4f}%{{opacity:0}}}}"
        ".l{opacity:0;animation:l .35s ease-out forwards}@keyframes l{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}"
        ".b{animation:b 1s step-end infinite}@keyframes b{50%{opacity:0}}"
        "@media(prefers-reduced-motion:reduce){.f,.b{animation:none}.f0,.l{opacity:1;animation:none}}"
    )
    body = (
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" fill="{BG}" stroke="#2a2725"/>'
        f'<path d="M1 38V13A12 12 0 0 1 13 1H{width - 13}A12 12 0 0 1 {width - 1} 13V38Z" fill="#171514"/>'
        '<circle cx="22" cy="20" r="6" fill="#ff5f57"/><circle cx="42" cy="20" r="6" fill="#febc2e"/><circle cx="62" cy="20" r="6" fill="#28c840"/>'
        f'<text x="{width / 2}" y="25" text-anchor="middle" class="d">john@jxhn: ~</text>'
        '<text x="26" y="66"><tspan class="k">$</tspan> neofetch</text>'
    )
    for index, frame in enumerate(frames):
        lines = "".join(
            f'<text class="a" x="{26 + (len(line) - len(line.lstrip())) * 8}" y="{98 + row * 13}" '
            f'textLength="{len(line.strip()) * 8}">{line.strip()}</text>'
            for row, line in enumerate(frame) if line.strip()
        )
        body += f'<g class="f f{index}" style="animation-delay:{index * duration / len(frames) - duration:.3f}s">{lines}</g>'
    created = date.fromisoformat(user["createdAt"][:10])
    rows = [
        ("Role", "Vibe Coder, Developer & Project Lead"),
        ("Location", user["location"] or "Switzerland"),
        ("Building", "apps, game plugins, extensions"),
        ("Languages", ", ".join(languages[:4])),
        ("On GitHub", f"since {created:%Y}"),
        ("Repos", f'{user["repositories"]["totalCount"]} public'),
        ("Stars", str(stars)),
        ("Followers", str(user["followers"]["totalCount"])),
        ("Web", "jxhn.ch"),
    ]
    x = 400
    lines = [f'<text class="h" x="{x}" y="100">john<tspan fill="{COPPER}">@</tspan>jxhn</text>',
             f'<path d="M{x} 114H{width - 40}" stroke="#3a3532"/>']
    lines += [
        f'<text class="k" x="{x}" y="{140 + i * 23}">{key}</text><text x="{x + 104}" y="{140 + i * 23}">{escape(value)}</text>'
        for i, (key, value) in enumerate(rows)
    ]
    palette = ["#5c2a1f", "#8f4130", "#c8644a", "#e07a5f", "#f0a58f", "#d9b88a", "#f4e3cf", "#ffffff"]
    lines.append("".join(f'<rect x="{x + i * 30}" y="348" width="30" height="16" fill="{c}"/>' for i, c in enumerate(palette)))
    body += "".join(f'<g class="l" style="animation-delay:{0.3 + i * 0.12:.2f}s">{line}</g>' for i, line in enumerate(lines))
    body += f'<text x="26" y="398" class="k">$</text><rect class="b" x="44" y="386" width="9" height="16" fill="{COPPER}"/>'
    return svg(width, height, f"Terminal profile card of {user['name']}", style, body)


def streaks(days):
    longest = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        longest = max(longest, run)
    tail = days[:-1] if days and not days[-1]["contributionCount"] else days
    current = 0
    for day in reversed(tail):
        if not day["contributionCount"]:
            break
        current += 1
    return current, longest


def skyline(calendar):
    width, height = 850, 470
    a, b = 13, 5.2
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    peak = max(1, max(day["contributionCount"] for day in days))
    ramp = [("#26221f", "#1b1816", "#141210"), ("#7a3a2a", "#5a2a1e", "#421e15"), ("#b0553d", "#86402d", "#632e20"),
            ("#e07a5f", "#b35d46", "#864433"), ("#ffc2ae", "#e08a70", "#b0634d")]
    cells = []
    for w, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count, d = day["contributionCount"], day["weekday"]
            ratio = math.sqrt(count / peak)
            level = 0 if not count else min(4, 1 + int(ratio * 4))
            cells.append((w + d, w, d, 3 + ratio * 105 if count else 3, level))
    body = f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" fill="{BG}" stroke="#2a2725"/>'
    for order, w, d, tall, level in sorted(cells):
        x, y = 114 + (w - d) * a, 118 + (w + d) * b
        top, left, right = ramp[level]
        g, k = a - 1.5, b - 0.6
        body += (
            f'<g class="u" style="animation-delay:{order * 0.03:.2f}s,{order * 0.09 - 6:.2f}s">'
            f'<path fill="{left}" d="M{x - g:.1f} {y - tall:.1f}l{g} {k:.1f}v{tall:.1f}l-{g} -{k:.1f}z"/>'
            f'<path fill="{right}" d="M{x + g:.1f} {y - tall:.1f}l-{g} {k:.1f}v{tall:.1f}l{g} -{k:.1f}z"/>'
            f'<path fill="{top}" d="M{x - g:.1f} {y - tall:.1f}l{g} -{k:.1f} {g} {k:.1f} -{g} {k:.1f}z"/></g>'
        )
    current, longest = streaks(days)
    body += (
        f'<text class="n" x="{width - 34}" y="62" text-anchor="end">{calendar["totalContributions"]:,}</text>'
        f'<text x="{width - 34}" y="84" text-anchor="end">contributions in the last year</text>'
        f'<text class="m" x="34" y="{height - 86}">{current} days</text><text x="34" y="{height - 68}">current streak</text>'
        f'<text class="m" x="34" y="{height - 40}">{longest} days</text><text x="34" y="{height - 22}">longest streak</text>'
    ).replace(">1 days<", ">1 day<")
    style = (
        f"text{{font:13px {MONO};fill:#a8a29e}}.n{{font-size:44px;font-weight:700;fill:{COPPER}}}.m{{font-size:20px;font-weight:700;fill:#fff}}"
        ".u{animation:u .6s ease-out backwards,w 6s ease-in-out infinite}"
        "@keyframes u{from{opacity:0}}@keyframes w{0%,30%,100%{transform:none}15%{transform:translateY(-7px)}}"
        "@media(prefers-reduced-motion:reduce){.u{animation:none}}"
    )
    return svg(width, height, f"3D skyline of {calendar['totalContributions']} contributions", style, body)


def main():
    user = fetch()
    repos = user["repositories"]["nodes"]
    sizes = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    languages = sorted(sizes, key=sizes.get, reverse=True)
    stars = sum(repo["stargazerCount"] for repo in repos)
    files = {
        "typing.svg": typing(["Hi, I'm John.", "Vibe coder.", "I build things that run.", "Desktop. Browser. Truck cabin.", "Made in Switzerland."]),
        "terminal.svg": terminal(user, stars, languages),
        "skyline.svg": skyline(user["contributionsCollection"]["contributionCalendar"]),
    }
    OUT.mkdir(exist_ok=True)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

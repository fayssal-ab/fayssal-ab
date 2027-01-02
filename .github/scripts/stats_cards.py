"""Draw the profile's two stats cards (dist/stats.svg, dist/languages.svg) in the profile colours."""
import json, math, os, re, urllib.request
from collections import Counter

USER = os.environ.get("PROFILE_USER", "fayssal-ab")
QUERY = """query($u:String!){user(login:$u){followers{totalCount} pullRequests{totalCount}
contributionsCollection{contributionCalendar{totalContributions}}
repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){nodes{name stargazerCount primaryLanguage{name}}}}}"""
# A language keeps its colour whatever its rank; everything else is grouped as "Other".
COLORS = {"TypeScript": "#f0503f", "Python": "#1fa3c4", "C#": "#c98a1b", "Java": "#8a6fe0", "JavaScript": "#e0689a"}
OTHER = "#806773"
PIXEL = "'Jersey 10', 'Courier New', monospace"
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"

req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
                             {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-cards"})
user = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
repos = [r for r in user["repositories"]["nodes"] if r["name"] != USER]
font = re.search(r"@font-face\{.*?\}", open("assets/hero.svg").read(), re.S).group(0)


def card(title, body, a, b):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="320" viewBox="0 0 600 320" role="img" aria-label="{title}">
<style>{font}</style><defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c0b15"/><stop offset="1" stop-color="#2b0a1d"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>
<rect x="1.5" y="1.5" width="597" height="317" rx="3" fill="url(#bg)" stroke="url(#edge)" stroke-width="2.5"/>
<text x="32" y="56" font-family="{PIXEL}" font-size="38" fill="#fff8f2">{title}</text>
{body}
</svg>
'''


rows = [("Contributions, last 12 months", user["contributionsCollection"]["contributionCalendar"]["totalContributions"]),
        ("Public projects", len(repos)), ("Pull requests", user["pullRequests"]["totalCount"]),
        ("Stars earned", sum(r["stargazerCount"] for r in user["repositories"]["nodes"])), ("Followers", user["followers"]["totalCount"])]
body = ""
for i, (label, value) in enumerate(rows):
    y = 106 + i * 45
    if i:
        body += f'<line x1="32" x2="568" y1="{y - 29}" y2="{y - 29}" stroke="#43182b" stroke-width="2"/>'
    body += (f'<rect x="32" y="{y - 12}" width="10" height="10" fill="#ff5a4a"/>'
             f'<text x="56" y="{y}" font-family="{SANS}" font-size="20" fill="#d9b8c4">{label}</text>'
             f'<text x="568" y="{y + 3}" text-anchor="end" font-family="{PIXEL}" font-size="34" fill="#fff8f2">{value:,}</text>')
stats = card("GitHub Stats", body, "#ff5a4a", "#5fdcff")

count = Counter(r["primaryLanguage"]["name"] for r in repos if r["primaryLanguage"])
parts = [(n, count[n], c) for n, c in COLORS.items() if count[n]]
rest = sum(count.values()) - sum(p[1] for p in parts)
if rest:
    parts.append(("Other", rest, OTHER))
total, body, angle = sum(p[1] for p in parts), "", -math.pi / 2
CX, CY, R, r = 452, 188, 104, 62
for i, (name, n, color) in enumerate(parts):
    end = angle + 2 * math.pi * n / total
    pt = lambda rad, t: f"{CX + rad * math.cos(t):.2f} {CY + rad * math.sin(t):.2f}"
    big = int(end - angle > math.pi)
    body += (f'<path fill="{color}" stroke="#230a19" stroke-width="3" d="M{pt(R, angle)}A{R} {R} 0 {big} 1 {pt(R, end)}'
             f'L{pt(r, end)}A{r} {r} 0 {big} 0 {pt(r, angle)}Z"/>')
    y = 104 + i * 37
    body += (f'<rect x="32" y="{y - 14}" width="16" height="16" fill="{color}"/>'
             f'<text x="60" y="{y}" font-family="{SANS}" font-size="20" fill="#d9b8c4">{name}</text>'
             f'<text x="290" y="{y + 2}" text-anchor="end" font-family="{PIXEL}" font-size="30" fill="#fff8f2">{n}</text>')
    angle = end
body += (f'<text x="{CX}" y="{CY + 8}" text-anchor="middle" font-family="{PIXEL}" font-size="50" fill="#fff8f2">{total}</text>'
         f'<text x="{CX}" y="{CY + 30}" text-anchor="middle" font-family="{SANS}" font-size="16" fill="#d9b8c4">projects</text>')
languages = card("Main Language by Project", body, "#5fdcff", "#ffa8b8")

os.makedirs("dist", exist_ok=True)
for name, svg in (("stats", stats), ("languages", languages)):
    with open(f"dist/{name}.svg", "w", encoding="utf-8") as f:
        f.write(svg)
print(rows, parts)

"""Draws assets/activity.svg: daily GitHub contributions, last 31 days. Stdlib only."""
import datetime as dt
import json
import os
import sys
import urllib.request

LOGIN = "zackyyr"
OUT = "assets/activity.svg"
DAYS = 31
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        sys.exit(f"GitHub API error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]][-DAYS:]


def draw(days):
    W, H, L, R, T, B = 752, 260, 48, 36, 24, 40
    peak = max(c for _, c in days)
    tick = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 250, 1000) if s * 4 >= peak)
    top = tick * 4
    px = lambda i: L + i * (W - L - R) / (len(days) - 1)
    py = lambda v: H - B - v * (H - T - B) / top
    pts = [(px(i), py(c)) for i, (_, c) in enumerate(days)]
    line = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        m = (x0 + x1) / 2
        line += f"C{m:.1f} {y0:.1f} {m:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
    o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{sum(c for _, c in days)} contributions in the last {len(days)} days">
<style>text{{font:12px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;fill:#8b949e}}</style>
<defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="#39d353" stop-opacity=".3"/><stop offset="1" stop-color="#39d353" stop-opacity="0"/></linearGradient></defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="#0d1117" stroke="#30363d"/>''']
    for i in range(5):
        y = py(i * tick)
        o.append(f'<path d="M{L} {y:.1f}H{W - R}" stroke="#21262d"/><text x="{L - 10}" y="{y + 4:.1f}" text-anchor="end">{i * tick}</text>')
    for i in range(0, len(days), 5):
        d = dt.date.fromisoformat(days[i][0])
        o.append(f'<text x="{px(i):.1f}" y="{H - 16}" text-anchor="middle">{d.strftime("%b")} {d.day}</text>')
    o.append(f'<path d="{line}V{H - B}H{L}Z" fill="url(#a)"/><path d="{line}" fill="none" stroke="#39d353" stroke-width="2"/>')
    o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="#39d353"/>' for x, y in pts]
    o.append("</svg>")
    os.makedirs("assets", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(o))


if __name__ == "__main__":
    draw(fetch())

"""Builds assets/stats.svg from live GitHub data. Needs GITHUB_TOKEN. Run by .github/workflows/stats.yml daily."""
import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from svgkit import C, Svg, tspans

USER = os.environ.get("GH_USER", "ugurkrca")
OUT = Path(os.environ.get("PROFILE_OUT", Path(__file__).resolve().parent.parent / "assets")) / "stats.svg"

QUERY = """query($login:String!){user(login:$login){
  createdAt followers{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){
    totalCount nodes{name stargazerCount pushedAt languages(first:10){edges{size node{name}}}}}
  contributionsCollection{totalCommitContributions contributionCalendar{totalContributions}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def build(u):
    repos = [r for r in u["repositories"]["nodes"] if r["name"].lower() != USER.lower()]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    now = datetime.now(timezone.utc)
    up = (now - datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))).days
    last = max((r["pushedAt"] for r in repos), default=None)
    cc = u["contributionsCollection"]

    W, H = 880, 236
    s = Svg(W, H, f"GitHub stats for {USER}")
    s.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{C["bg"]}" stroke="{C["line"]}"/>')
    D, A, HOT = C["dim"], C["amber"], C["hot"]
    s.text(24, 34, tspans([("ugur@gtu", HOT, 700), (":~$ ", D), ("ghfetch --live", A)]), 14, raw=True)

    rows = [
        ("uptime", f"{up // 365}y {up % 365}d on github"),
        ("repos", f"{len(repos)} public · ★ {sum(r['stargazerCount'] for r in repos)}"),
        ("commits", f"{cc['totalCommitContributions']} in the last year"),
        ("contribs", f"{cc['contributionCalendar']['totalContributions']} in the last year"),
        ("followers", str(u["followers"]["totalCount"])),
        ("last push", last[:10] if last else "-"),
    ]
    for i, (k, v) in enumerate(rows):
        y = 68 + i * 24
        s.text(24, y, k, 13, D)
        s.text(120, y, v, 13, A, cls=s.anim([("0%", "opacity:0"), ("100%", "opacity:1")], 0.4, 0.1 * i, once=True))

    bx, bw = 470, 270
    s.text(bx, 68, "languages (bytes)", 13, D)
    for i, (name, size) in enumerate(top):
        y = 92 + i * 24
        frac = size / total
        s.text(bx, y, name, 13, HOT if i == 0 else A)
        s.add(f'<rect x="{bx + 100}" y="{y - 10}" width="{bw - 100}" height="10" rx="2" fill="{C["tile"]}"/>')
        g = s.anim([("0%", "transform:scaleX(0)"), ("100%", "transform:scaleX(1)")], 1.2, 0.3 + 0.12 * i,
                   origin="left", timing="cubic-bezier(.2,.8,.2,1)", once=True)
        s.add(f'<rect class="{g}" x="{bx + 100}" y="{y - 10}" width="{(bw - 100) * frac:.1f}" height="10" rx="2" '
              f'fill="{HOT if i == 0 else A}"/>')
        s.text(W - 24, y, f"{frac * 100:4.1f}%", 13, D, anchor="end")
    s.text(W - 24, H - 16, f"updated {now:%Y-%m-%d %H:%M} UTC by github actions", 10.5, C["faint"], anchor="end")
    return s


def same_stats(a, b):
    """True when two renders differ only in the 'updated ... UTC' footer"""
    strip = lambda s: re.sub(r"updated [^<]*UTC", "", s)
    return strip(a) == strip(b)


if __name__ == "__main__":
    new = build(fetch()).render()
    if OUT.exists() and same_stats(OUT.read_text(), new):
        print("stats unchanged, keeping", OUT)
    else:
        OUT.write_text(new)
        print("wrote", OUT)

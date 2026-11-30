"""Genera assets/stats.svg con datos reales de GitHub (últimos 12 meses)."""
import json, os, urllib.request

USER = os.environ.get("GH_USER", "santinohicke")
Q = """{ user(login:"%s"){
  repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
  contributionsCollection{ totalCommitContributions restrictedContributionsCount totalPullRequestContributions
    contributionCalendar{ weeks{ contributionDays{ contributionCount }}}}}}""" % USER

req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q}).encode(),
                             {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
u = json.load(urllib.request.urlopen(req))["data"]["user"]
c = u["contributionsCollection"]
days = [d["contributionCount"] for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]

best = run = 0
for n in days:
    run = run + 1 if n else 0
    best = max(best, run)
cur = 0
for i, n in enumerate(reversed(days)):
    if n: cur += 1
    elif i == 0: continue  # hoy todavía sin commits no corta la racha
    else: break

cards = [
    (c["totalCommitContributions"] + c["restrictedContributionsCount"], "commits", "último año"),
    (cur, "días", "racha actual"),
    (u["repositories"]["totalCount"], "repos", "públicos"),
    (c["totalPullRequestContributions"], "PRs", "último año"),
]
W, H, G = 190, 96, 14
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{4*W+3*G}" height="{H}" viewBox="0 0 {4*W+3*G} {H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">']
for i, (num, unit, label) in enumerate(cards):
    x = i * (W + G)
    out.append(f'<rect x="{x+.5}" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="#0d1117" stroke="#30363d"/>')
    out.append(f'<text x="{x+18}" y="50" font-size="32" font-weight="700" fill="#3fb950">{num}</text>')
    out.append(f'<text x="{x+18}" y="76" font-size="13" fill="#8b949e">{unit} · {label}</text>')
out.append("</svg>")
os.makedirs("assets", exist_ok=True)
open("assets/stats.svg", "w", encoding="utf-8").write("\n".join(out))
print(cards)

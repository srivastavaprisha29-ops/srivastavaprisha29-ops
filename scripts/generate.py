#!/usr/bin/env python3
"""Generate profile SVG charts from public GitHub API observations. No sample metrics."""
import os, json, html, urllib.request
from pathlib import Path
from collections import Counter
from datetime import datetime, timedelta, timezone
USER="srivastavaprisha29-ops"
OUT=Path("assets");OUT.mkdir(exist_ok=True)
HEAD={"Accept":"application/vnd.github+json","User-Agent":"prisha-profile-readme","X-GitHub-Api-Version":"2022-11-28"}
if os.getenv("GITHUB_TOKEN"): HEAD["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
def api(path):
    req=urllib.request.Request("https://api.github.com"+path,headers=HEAD)
    with urllib.request.urlopen(req,timeout=30) as response: return json.load(response)
def safe(s):return html.escape(str(s),quote=True)
def txt(x,y,s,size=17,color="#eae4ee",weight="400"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" font-family="Arial,Helvetica,sans-serif">{safe(s)}</text>'
def panel(width,height,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}"><defs><linearGradient id="g"><stop stop-color="#e5a3c8"/><stop offset=".52" stop-color="#c3b4e0"/><stop offset="1" stop-color="#9dcce9"/></linearGradient></defs><rect x="1" y="1" rx="17" width="{width-2}" height="{height-2}" stroke="#51495e" fill="#111521"/>{body}</svg>'
def save(name,w,h,body):(OUT/name).write_text(panel(w,h,body),encoding="utf-8")
profile=api("/users/"+USER)
repos=[]
for p in range(1,8):
    batch=api(f"/users/{USER}/repos?type=owner&per_page=100&page={p}")
    repos.extend(batch)
    if len(batch)<100:break
events=[]
for p in range(1,4):
    batch=api(f"/users/{USER}/events/public?per_page=100&page={p}")
    events.extend(batch)
    if len(batch)<100:break
now=datetime.now(timezone.utc)
stars=sum(r.get("stargazers_count",0) for r in repos)
unique={r["id"]:r for r in repos if not r.get("fork")}
values=[("Public repositories",profile["public_repos"]),("Stars on public repos",stars),("Recent public push events",sum(e["type"]=="PushEvent" for e in events)),("Recent public PR events",sum(e["type"]=="PullRequestEvent" for e in events))]
body=txt(32,47,"GITHUB / PUBLIC ACTIVITY",20,"#efc6dd","600")+txt(32,76,"Updated "+now.strftime("%d %b %Y UTC"),13,"#afbcd0")
for i,(label,val) in enumerate(values):
    x=32+i*270
    body+=f'<rect x="{x}" y="107" width="253" height="125" rx="12" fill="#1a1b2b" stroke="#443d50"/>'
    body+=txt(x+17,154,val,35,"#ebc6df","600")+txt(x+17,187,label,14,"#bac4d6")
body+=txt(32,266,"Events are recent public activity only; not lifetime commit counts.",14,"#aab6cb")
save("analytics.svg",1120,293,body)
languages=Counter(r.get("language") for r in unique.values() if r.get("language"))
total=sum(languages.values())
pal=["#e5a3c8","#b6b0dc","#9ecae8","#cba3d1","#8a8bb6","#daa5b4","#7aabbd"]
body=txt(28,43,"TOP LANGUAGES BY REPOSITORY",18,"#efc6dd","600")
import math
offset=0
circ=2*math.pi*59
for i,(name,count) in enumerate(languages.most_common(7)):
    arc=count/total*circ
    body+=f'<circle cx="125" cy="155" r="59" fill="none" stroke="{pal[i]}" stroke-width="24" stroke-dasharray="{arc:.3f} {circ-arc:.3f}" stroke-dashoffset="{-offset:.3f}" transform="rotate(-90 125 155)"/>'
    offset+=arc
    body+=f'<rect x="240" y="{75+i*25}" width="10" height="10" rx="2" fill="{pal[i]}"/>'
    body+=txt(261,85+i*25,f"{name}: {count}",14,"#d8d5e1")
body+=txt(125,163,total,27,"#efd0e2","600")
save("languages.svg",545,285,body)
counts=Counter(e.get("created_at","")[:10] for e in events)
body=txt(26,43,"RECENT PUBLIC ACTIVITY / 42 DAYS",17,"#efc6dd","600")
for i in range(42):
    d=(now.date()-timedelta(days=41-i)).isoformat()
    n=counts[d];color=["#262b3d","#57536e","#8f78a0","#d9a0c8","#a6c8e7"][min(n,4)]
    x=29+(i%21)*23;y=80+(i//21)*38
    body+=f'<rect x="{x}" y="{y}" width="17" height="21" rx="3" fill="{color}"/>'
body+=txt(28,199,"Public-event API has limited retention; empty cells may be unobserved.",12,"#aeb9cc")
save("activity.svg",545,225,body)
print("Charts generated",now.isoformat())

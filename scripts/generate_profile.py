#!/usr/bin/env python3
"""Build Dark Andr0xy's live contribution SVGs using GitHub GraphQL and stdlib only."""
import datetime as dt
import html
import json
import math
import os
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'profile/config.json').read_text())
USER = CFG['username']
ACCENT = CFG.get('accent', '#39ff88')
QUERY = '''query($login:String!,$after:String,$from:DateTime!,$to:DateTime!){user(login:$login){name login repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,after:$after){totalCount pageInfo{hasNextPage endCursor} nodes{stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}} contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday date}}}}}}'''
E = lambda x: html.escape(str(x), quote=True)


def fetch():
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('GITHUB_TOKEN is required')
    now = dt.datetime.now(dt.timezone.utc)
    variables = {'login': USER, 'after': None,
        'from': (now-dt.timedelta(days=365)).isoformat(timespec='seconds').replace('+00:00','Z'),
        'to': now.isoformat(timespec='seconds').replace('+00:00','Z')}
    repos, user = [], None
    while True:
        body = json.dumps({'query': QUERY, 'variables': variables}).encode()
        req = Request('https://api.github.com/graphql', data=body, headers={
            'Authorization': 'bearer '+token, 'Content-Type': 'application/json', 'User-Agent': 'dark-andr0xy-profile'})
        with urlopen(req, timeout=60) as response:
            payload = json.load(response)
        if payload.get('errors'):
            raise RuntimeError(json.dumps(payload['errors']))
        user = payload['data']['user']
        if not user:
            raise RuntimeError('GitHub user not found: '+USER)
        page = user['repositories']
        repos.extend(page['nodes'])
        if not page['pageInfo']['hasNextPage']:
            break
        variables['after'] = page['pageInfo']['endCursor']
    cc = user['contributionsCollection']
    cal = cc['contributionCalendar']
    days = [d for w in cal['weeks'] for d in w['contributionDays']]
    best = run = 0
    for d in days:
        run = run+1 if d['contributionCount'] else 0
        best = max(best, run)
    langs = {}
    for repo in repos:
        for edge in repo['languages']['edges']:
            name = edge['node']['name']
            item = langs.setdefault(name, {'size': 0, 'color': edge['node'].get('color') or ACCENT})
            item['size'] += edge['size']
    return {'weeks':cal['weeks'], 'total':cal['totalContributions'],
        'commits':cc['totalCommitContributions'], 'prs':cc['totalPullRequestContributions'],
        'issues':cc['totalIssueContributions'], 'stars':sum(r['stargazerCount'] for r in repos),
        'forks':sum(r['forkCount'] for r in repos), 'repos':user['repositories']['totalCount'],
        'streak':best, 'active':sum(bool(d['contributionCount']) for d in days),
        'languages':sorted(langs.items(), key=lambda x:-x[1]['size']),
        'updated':now.strftime('%d %b %Y %H:%M UTC')}


def activity(d):
    """Publish aggregate counts only, in chronological order for both portfolio charts."""
    days = [day for week in d["weeks"] for day in week["contributionDays"]]
    if not days:
        raise ValueError("Empty contribution calendar")
    start = dt.date.fromisoformat(days[0]["date"])
    counts = []
    for offset, day in enumerate(days):
        if day["date"] != (start + dt.timedelta(days=offset)).isoformat():
            raise ValueError("Incomplete contribution calendar")
        counts.append(day["contributionCount"])
    if sum(counts) != d["total"]:
        raise ValueError("Inconsistent contribution total")
    return {**{key: d[key] for key in ("commits", "prs", "issues", "repos", "stars", "forks")},
            "start": start.isoformat(), "counts": counts}


def city(d):
    """Draw the oldest week on the left. Paint the nearest faces last."""
    cells = [(w, day["weekday"], day["contributionCount"])
             for w, week in enumerate(d["weeks"]) for day in week["contributionDays"]]
    peak = max((count for _, _, count in cells), default=0) or 1
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 520" width="1200" height="520" role="img" aria-label="Animated contribution city for {E(USER)}">
    <defs>
      <linearGradient id="sky" x2=".8" y2="1"><stop stop-color="#071614"/><stop offset="1" stop-color="#102329"/></linearGradient>
      <pattern id="stars" width="48" height="48" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#5fbc9b" opacity=".2"/></pattern>
    </defs>
    <style>
      @keyframes build {{ from {{ transform:scaleY(.08) }} to {{ transform:scaleY(1) }} }}
      @media (prefers-reduced-motion:no-preference) {{ .tower {{ animation:build .8s cubic-bezier(.16,1,.3,1) both }} }}
    </style>
    <rect width="1200" height="520" rx="22" fill="url(#sky)"/>
    <rect width="1200" height="520" rx="22" fill="url(#stars)"/>
    <g font-family="monospace">
      <text x="40" y="48" fill="{ACCENT}" font-size="19">~/contribution-city</text>
      <text x="38" y="121" fill="#effff9" font-weight="bold" font-size="70">{d['total']:,}</text>
      <text x="42" y="153" fill="#b2cbc5" font-size="19">contributions · last 12 months</text>
      <text x="42" y="191" fill="{ACCENT}" font-size="17">{d['active']} active days</text>
      <path d="M864 34V452M40 458H1160" stroke="#35544a"/>
    </g>"""]
    for w, day, n in sorted(cells, key=lambda c: (c[1]*13 - c[0]*2.4)):
        x = 42 + 13.3*w + day*14
        y = 350 - w*2.4 + day*13
        height = 3 if not n else 11 + 150*(n/peak)**.58
        top, front, side = ("#214339", "#132f29", "#122820")
        if n:
            top, front, side = ("#9affc6", "#279f76", "#135d4f") if n < peak/2 else ("#fdde8c", "#ed9953", "#af603a")
        out.append(f'<g transform="translate({x:.1f} {y:.1f})"><g class="tower" style="animation-delay:{w*.019:.3f}s">')
        out.append(f'<path d="M-6 1L1 7V{7-height:.1f}L-6 {1-height:.1f}Z" fill="{side}"/>')
        out.append(f'<path d="M1 7L13 5V{5-height:.1f}L1 {7-height:.1f}Z" fill="{front}"/>')
        out.append(f'<path d="M-6 {1-height:.1f}l12 -2 7 6 -12 2Z" fill="{top}"/>')
        if n:
            for floor in range(3, int(height)-5, 10):
                out.append(f'<path d="M3 {-floor}l7 -1" stroke="#d6ffdf" stroke-opacity=".52" stroke-width="2"/>')
        out.append('</g></g>')
    metrics = [("Best streak", f"{d['streak']} days"), ("Commits", d["commits"]),
               ("Pull requests", d["prs"]), ("Stars", d["stars"]), ("Forks", d["forks"])]
    out.append('<g font-family="monospace" font-size="19">')
    for i, (name, value) in enumerate(metrics):
        y = 55 + i*37
        out.append(f'<text x="893" y="{y}" fill="#b2cbc5">{name}</text><text x="1160" y="{y}" text-anchor="end" fill="{ACCENT}">{value}</text>')
    out.append('<text x="893" y="262" fill="#effff9" font-size="18">Languages by code size</text>')
    total = sum(info["size"] for _, info in d["languages"]) or 1
    for i, (name, info) in enumerate(d["languages"][:5]):
        y = 296 + i*34
        pct = 100 * info["size"]/total
        out.append(f'<text x="893" y="{y}" fill="#d3eae3" font-size="16">{E(name[:18])}</text><text x="1160" y="{y}" text-anchor="end" fill="#b2cbc5" font-size="16">{pct:.1f}%</text>')
        out.append(f'<rect x="893" y="{y+6}" width="264" height="4" fill="#254139"/><rect x="893" y="{y+6}" width="{2.64*pct:.1f}" height="4" fill="{E(info["color"])}"/>')
    out.append(f'<text x="40" y="494" fill="#b2cbc5" font-size="16">One building per day · taller means more contributions</text><text x="1160" y="494" text-anchor="end" fill="#b2cbc5" font-size="16">{E(d["updated"])}</text></g></svg>')
    return "".join(out)


def fish(d):
    weeks=d['weeks']; days=[(w,day['weekday'],day['contributionCount']) for w,week in enumerate(weeks) for day in week['contributionDays']]
    empty=sorted(((w,day) for w,day,count in days if count==0), key=lambda p: (p[0], -p[1] if p[0]%2 else p[1]))
    pitch,cell,gx,gy=19,14,55,60; W,H=1120,230
    pts=[(gx+w*pitch+cell/2,gy+day*pitch+cell/2) for w,day in empty]
    dist=[0.0]
    for a,b in zip(pts,pts[1:]): dist.append(dist[-1]+math.dist(a,b))
    length=dist[-1] if dist and dist[-1] else 1; duration=max(45,min(180,length/45))
    path=('M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)) if pts else f'M{gx},{gy} L{W-gx},{gy}'
    if len(pts) == 1:
        path += f' l0.1,0'
    index={key:i for i,key in enumerate(empty)}; mx=max((c for _,_,c in days),default=1) or 1
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Fish swims through empty contribution days">',
      '<defs><linearGradient id="water" x2="0" y2="1"><stop stop-color="#0b1d19"/><stop offset="1" stop-color="#06110f"/></linearGradient><linearGradient id="fish" x2="0" y2="1"><stop stop-color="#c8ffda"/><stop offset="1" stop-color="#36c978"/></linearGradient></defs>',
      '<rect width="1120" height="230" rx="18" fill="url(#water)"/>']
    for day in range(7):
        y=gy+day*pitch
        for w,weekday,count in days:
            if weekday!=day: continue
            x=gx+w*pitch
            if count:
                out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{ACCENT}" opacity="{min(.95,.28+count/mx*.65):.2f}"/>')
            else:
                frac=max(.005,min(.985,dist[index[(w,weekday)]]/length)); end=min(.999,frac+.006)
                out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="#ffffff" opacity=".055"/><circle cx="{x+cell/2}" cy="{y+cell/2}" r="1.7" fill="#b8f4ff"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{frac:.4f};{end:.4f};1" dur="{duration:.1f}s" repeatCount="indefinite"/></circle>')
    startx,starty=pts[0] if pts else (gx,gy)
    fish_body='<g transform="scale(1.15)"><ellipse rx="13" ry="7" fill="url(#fish)"/><path d="M-11 0 L-21 -8 L-19 0 L-21 8 Z" fill="#ffb15e"><animateTransform attributeName="transform" type="rotate" values="-12 -11 0;12 -11 0;-12 -11 0" dur=".7s" repeatCount="indefinite"/></path><circle cx="7" cy="-1" r="1.7" fill="#07130c"/></g>'
    if pts:
        out.append(f'<path id="fish-route" d="{path}" fill="none"/><g transform="translate({startx:.1f} {starty:.1f})">{fish_body}<animate attributeName="opacity" values="1;0" begin="0s" dur=".4s" fill="freeze"/></g><g opacity="0">{fish_body}<animate attributeName="opacity" values="0;1" begin=".4s" dur=".2s" fill="freeze"/><animateMotion dur="{duration:.1f}s" repeatCount="indefinite" rotate="auto"><mpath href="#fish-route"/></animateMotion></g>')
    else:
        out.append('<g transform="translate(35 120)">'+fish_body+'</g>')
    active=sum(bool(c) for _,_,c in days)
    out.append(f'<text x="40" y="32" fill="{ACCENT}" font-family="monospace" font-size="18">~/contribution-fish-tank</text><text x="1080" y="32" fill="#8da596" font-family="monospace" font-size="16" text-anchor="end">Dots mark days with no contributions</text><text x="40" y="205" fill="#8da596" font-family="monospace" font-size="16">{active} active days · {d["total"]:,} contributions · {len(empty)} food dots</text></svg>')
    return ''.join(out)


def stats(d):
    items=[('CONTRIBUTIONS',d['total']),('COMMITS',d['commits']),('PULL REQUESTS',d['prs']),('ISSUES',d['issues']),('STARS',d['stars']),('PUBLIC REPOS',d['repos'])]
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="170" viewBox="0 0 1100 170" role="img" aria-label="GitHub activity statistics"><rect width="1100" height="170" rx="18" fill="#080d0a" stroke="#24432d"/>']
    for i,(label,val) in enumerate(items):
        x=18+i*180
        out.append(f'<rect x="{x}" y="18" width="164" height="134" rx="12" fill="#0d1510" stroke="#1d3826"/><text x="{x+14}" y="50" fill="#8da596" font-family="monospace" font-size="15">{label}</text><text x="{x+14}" y="104" fill="{ACCENT}" font-family="monospace" font-size="38" font-weight="700">{val:,}</text><text x="{x+14}" y="129" fill="#8da596" font-family="Arial" font-size="14">{('last 12 months' if i<4 else 'public repos')}</text>')
    return ''.join(out)+'</svg>'


def main():
    d=fetch(); folder=ROOT/'profile'; folder.mkdir(exist_ok=True)
    (folder/'activity.json').write_text(json.dumps(activity(d), separators=(',', ':'))+'\n', encoding='utf-8')
    for name,svg in [('city-3d.svg',city(d)),('fish.svg',fish(d)),('stats.svg',stats(d))]:
        (folder/name).write_text(svg,encoding='utf-8'); print('Generated',folder/name)

if __name__=='__main__': main()

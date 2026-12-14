#!/usr/bin/env python3
"""Build Dark Andr0xy's live contribution SVGs using GitHub GraphQL and stdlib only."""
import datetime as dt
import colorsys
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
QUERY = '''query($login:String!,$after:String,$from:DateTime!,$to:DateTime!){user(login:$login){name login repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,after:$after){totalCount pageInfo{hasNextPage endCursor} nodes{stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}} contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday date}}}}}}}'''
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
    return {'weeks':cal['weeks'][-53:], 'total':cal['totalContributions'],
        'commits':cc['totalCommitContributions'], 'prs':cc['totalPullRequestContributions'],
        'issues':cc['totalIssueContributions'], 'stars':sum(r['stargazerCount'] for r in repos),
        'forks':sum(r['forkCount'] for r in repos), 'repos':user['repositories']['totalCount'],
        'streak':best, 'active':sum(bool(d['contributionCount']) for d in days),
        'languages':sorted(langs.items(), key=lambda x:-x[1]['size']),
        'updated':dt.datetime.now(dt.timezone.utc).strftime('%d %b %Y %H:%M UTC')}


def city(d):
    W,H=1200,620; out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated contribution city for {E(USER)}">',
      '<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#102016"/><stop offset="1" stop-color="#080d0a"/></linearGradient><radialGradient id="halo"><stop stop-color="#39ff88" stop-opacity=".25"/><stop offset="1" stop-color="#39ff88" stop-opacity="0"/></radialGradient></defs>',
      '<rect width="1200" height="620" rx="20" fill="url(#sky)"/><ellipse cx="490" cy="340" rx="420" ry="240" fill="url(#halo)"/>']
    cells=[(w,day['weekday'],day['contributionCount']) for w,week in enumerate(d['weeks']) for day in week['contributionDays']]
    mx=max((c for _,_,c in cells),default=1) or 1
    for i in range(35):
        x=30+(i*197)%850; y=35+(i*83)%230
        out.append(f'<circle cx="{x}" cy="{y}" r="1.2" fill="#e4ffeb" opacity=".35"><animate attributeName="opacity" values=".1;.7;.1" dur="{3+i%5}s" repeatCount="indefinite"/></circle>')
    for w,day,count in cells:
        x=155+w*14-day*7; y=310+w*3+day*8; h=3 if not count else 7+78*(count/mx)**.62
        a=(x,y-h); b=(x+5,y+3-h); c=(x,y+6-h); e=(x-5,y+3-h)
        if count:
            light=min(.76,.48+.28*count/mx); rgb=colorsys.hls_to_rgb(140/360,light,.78); top='#'+''.join(f'{round(v*255):02x}' for v in rgb); left='#1c7844'; right='#145331'
        else: top='#14251a'; left='#0e1a12'; right='#102016'
        out.append(f'<polygon points="{x-5},{y+3} {x},{y+6} {c[0]},{c[1]} {e[0]},{e[1]}" fill="{left}"/>')
        out.append(f'<polygon points="{x+5},{y+3} {x},{y+6} {c[0]},{c[1]} {b[0]},{b[1]}" fill="{right}"/>')
        out.append(f'<polygon points="{a[0]},{a[1]} {b[0]},{b[1]} {c[0]},{c[1]} {e[0]},{e[1]}" fill="{top}" stroke="#baffce" stroke-opacity=".2" stroke-width=".4"><animate attributeName="opacity" values=".85;1;.85" dur="{3+w%4}s" repeatCount="indefinite"/></polygon>')
    out.append(f'<text x="40" y="55" fill="{ACCENT}" font-family="monospace" font-size="16">~/contribution-city</text><text x="40" y="102" fill="#e5f4e9" font-family="monospace" font-size="34" font-weight="700">{d["total"]:,}</text><text x="40" y="127" fill="#8da596" font-family="Arial" font-size="14">contributions · last 12 months</text>')
    metrics=[('COMMITS',d['commits']),('PULL REQUESTS',d['prs']),('STARS',d['stars']),('FORKS',d['forks']),('PUBLIC REPOS',d['repos']),('BEST STREAK',str(d['streak'])+' days')]
    for i,(label,val) in enumerate(metrics):
        x=930+(i%2)*126; y=78+(i//2)*88
        out.append(f'<rect x="{x}" y="{y}" width="112" height="70" rx="10" fill="#0d1510" stroke="#25452f"/><text x="{x+10}" y="{y+20}" fill="#8da596" font-family="monospace" font-size="8.5">{label}</text><text x="{x+10}" y="{y+51}" fill="{ACCENT if i<2 else "#e5f4e9"}" font-family="monospace" font-size="20" font-weight="700">{E(val)}</text>')
    out.append('<text x="930" y="370" fill="#e5f4e9" font-family="Arial" font-size="15" font-weight="700">Top languages by code size</text>')
    total=sum(v['size'] for _,v in d['languages']) or 1
    for i,(name,v) in enumerate(d['languages'][:5]):
        y=399+i*35; pct=v['size']/total*100
        out.append(f'<circle cx="938" cy="{y-4}" r="4" fill="{E(v["color"])}"/><text x="950" y="{y}" fill="#e5f4e9" font-family="Arial" font-size="12">{E(name)}</text><text x="1160" y="{y}" fill="#8da596" font-family="monospace" font-size="11" text-anchor="end">{pct:.1f}%</text><rect x="950" y="{y+7}" width="210" height="4" rx="2" fill="#1c3022"/><rect x="950" y="{y+7}" width="{210*pct/100:.1f}" height="4" rx="2" fill="{E(v["color"])}"/>')
    out.append(f'<text x="40" y="590" fill="#8da596" font-family="monospace" font-size="10">one building per day · height reflects contributions · refreshed {E(d["updated"])}</text></svg>')
    return ''.join(out)


def fish(d):
    weeks=d['weeks']; days=[(w,day['weekday'],day['contributionCount']) for w,week in enumerate(weeks) for day in week['contributionDays']]
    empty=[(w,day) for w,day,count in days if count==0]; pitch,cell,gx,gy=18,13,40,60; W,H=1120,230
    pts=[(gx+w*pitch+cell/2,gy+day*pitch+cell/2) for w,day in empty]
    dist=[0.0]
    for a,b in zip(pts,pts[1:]): dist.append(dist[-1]+math.dist(a,b))
    length=dist[-1] if dist and dist[-1] else 1; duration=max(45,min(180,length/45))
    path=('M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)) if pts else f'M{gx},{gy} L{W-gx},{gy}'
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
    out.append(f'<path id="fish-route" d="{path}" fill="none"/><g transform="translate({startx:.1f} {starty:.1f})">{fish_body}<animate attributeName="opacity" values="1;0" begin="0s" dur=".4s" fill="freeze"/></g><g opacity="0">{fish_body}<animate attributeName="opacity" values="0;1" begin=".4s" dur=".2s" fill="freeze"/><animateMotion dur="{duration:.1f}s" repeatCount="indefinite" rotate="auto"><mpath href="#fish-route"/></animateMotion></g>')
    active=sum(bool(c) for _,_,c in days)
    out.append(f'<text x="40" y="32" fill="{ACCENT}" font-family="monospace" font-size="14">~/contribution-fish-tank</text><text x="1080" y="32" fill="#8da596" font-family="monospace" font-size="10" text-anchor="end">the fish follows empty days · contributions stay</text><text x="40" y="205" fill="#8da596" font-family="monospace" font-size="10">{active} active days · {d["total"]:,} contributions · {len(empty)} food dots</text></svg>')
    return ''.join(out)


def stats(d):
    items=[('CONTRIBUTIONS',d['total']),('COMMITS',d['commits']),('PULL REQUESTS',d['prs']),('ISSUES',d['issues']),('STARS',d['stars']),('PUBLIC REPOS',d['repos'])]
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="170" viewBox="0 0 1100 170" role="img" aria-label="GitHub activity statistics"><rect width="1100" height="170" rx="18" fill="#080d0a" stroke="#24432d"/>']
    for i,(label,val) in enumerate(items):
        x=18+i*180
        out.append(f'<rect x="{x}" y="18" width="164" height="134" rx="12" fill="#0d1510" stroke="#1d3826"/><text x="{x+14}" y="50" fill="#8da596" font-family="monospace" font-size="10">{label}</text><text x="{x+14}" y="104" fill="{ACCENT}" font-family="monospace" font-size="30" font-weight="700">{val:,}</text><text x="{x+14}" y="129" fill="#8da596" font-family="Arial" font-size="10">{('last 12 months' if i<4 else 'public repos')}</text>')
    return ''.join(out)+'</svg>'


def main():
    d=fetch(); folder=ROOT/'profile'; folder.mkdir(exist_ok=True)
    for name,svg in [('city-3d.svg',city(d)),('fish.svg',fish(d)),('stats.svg',stats(d))]:
        (folder/name).write_text(svg,encoding='utf-8'); print('Generated',folder/name)

if __name__=='__main__': main()
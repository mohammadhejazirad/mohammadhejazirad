"""Draw the last 12 complete UTC weeks of GitHub contributions."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json
import subprocess

today = datetime.now(timezone.utc).date()
end = today
end -= timedelta(days=end.weekday()+1)
start = end - timedelta(days=83)
query = """query($from: DateTime!, $to: DateTime!) {
  user(login:"mohammadhejazirad") {
    repositories(privacy:PUBLIC, ownerAffiliations:OWNER) {totalCount}
    followers {totalCount}
    contributionsCollection(from:$from,to:$to) {
      contributionCalendar {weeks {contributionDays {date contributionCount}}}
    }
  }
}"""
raw = subprocess.check_output([
    'gh','api','graphql','-f','query='+query,
    '-f',f'from={start}T00:00:00Z','-f',f'to={end}T23:59:59Z'
])
user = json.loads(raw)['data']['user']
calendar = user['contributionsCollection']['contributionCalendar']
counts = {d['date']: d['contributionCount'] for w in calendar['weeks'] for d in w['contributionDays']}
days = [counts[str(start+timedelta(days=i))] for i in range(84)]
weeks = [sum(days[i:i+7]) for i in range(0,84,7)]
stats = [('Public repos', user['repositories']['totalCount']), ('Followers',user['followers']['totalCount']),
         ('Contributions',sum(days)), ('Active days',sum(n>0 for n in days))]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="420" viewBox="0 0 1000 420">',
       '<style>text{font-family:Arial,sans-serif;fill:#c5d6ec;font-size:19px}.value{font-size:38px;font-weight:bold;fill:#63efd8}@media(prefers-reduced-motion:no-preference){rect.bar{transform-box:fill-box;transform-origin:bottom;animation:grow .8s both}@keyframes grow{from{transform:scaleY(0)}}}</style>',
       '<rect width="1000" height="420" rx="22" fill="#0c1c31"/>']
for i,(label,n) in enumerate(stats):
    x=40+240*i
    svg.append(f'<text x="{x}" y="46">{label}</text><text x="{x}" y="93" class="value">{n:,}</text>')
svg.append(f'<text x="960" y="411" text-anchor="end" style="font-size:14px">Updated {today:%d %b %Y}</text>')
svg.append(f'<text x="40" y="146">Weekly contributions</text><text x="960" y="146" text-anchor="end">{start:%d %b %Y} – {end:%d %b %Y} UTC</text>')
for i,n in enumerate(weeks):
    x=76+i*77
    y=346-round(138*n/max(1,max(weeks)))
    label=start+timedelta(days=7*i)
    color='#62efda' if n==max(weeks) else '#679df5'
    svg.append(f'<rect class="bar" x="{x-22}" y="{y}" width="44" height="{346-y}" rx="7" fill="{color}" style="animation-delay:{i*50}ms"/>')
    svg.append(f'<text x="{x}" y="{y-13}" text-anchor="middle">{n}</text><text x="{x}" y="384" text-anchor="middle" style="font-size:16px">{label:%d %b}</text>')
Path('activity.svg').write_text('\n'.join(svg+['</svg>'])+'\n')

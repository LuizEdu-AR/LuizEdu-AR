import os,json,urllib.request,html,collections
from pathlib import Path

def query(q,**variables):
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':q,'variables':variables}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-activity'})
    with urllib.request.urlopen(req,timeout=60) as r: data=json.load(r)
    if data.get('errors'): raise RuntimeError(data['errors'])
    return data['data']['user']
user=os.environ['PROFILE_USER']
a=query('''query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}''',login=user)['contributionsCollection']
langs=collections.Counter(); stars=0; count=0; cursor=None
while True:
    r=query('''query($login:String!,$cursor:String){user(login:$login){repositories(first:50,after:$cursor,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false){pageInfo{hasNextPage endCursor} nodes{stargazerCount languages(first:100){edges{size node{name}}}}}}}''',login=user,cursor=cursor)['repositories']
    for repo in r['nodes']:
        count+=1; stars+=repo['stargazerCount']
        for e in repo['languages']['edges']: langs[e['node']['name']]+=e['size']
    if not r['pageInfo']['hasNextPage']: break
    cursor=r['pageInfo']['endCursor']
cal=a['contributionCalendar']; out=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="390" viewBox="0 0 720 390"><rect width="720" height="390" rx="10" fill="#161B22"/>']
def txt(x,y,t,size=13,color='#E6EDF3'):
    out.append(f'<text x="{x}" y="{y}" font-family="Verdana,Arial,sans-serif" font-size="{size}" fill="{color}">{html.escape(str(t))}</text>')
txt(24,32,'GitHub Activity · Last year',19,'#43FFD1')
for i,(label,val) in enumerate([('Contributions',cal['totalContributions']),('Commits',a['totalCommitContributions']),('Pull requests',a['totalPullRequestContributions']),('Public repo stars',stars)]):
    x=24+i*174; txt(x,62,label,11); txt(x,87,val,22,'#43FFD1')
colors=['#30363D','#16483F','#1D7964','#2BBD99','#43FFD1']
for x,w in enumerate(cal['weeks']):
    for y,d in enumerate(w['contributionDays']):
        n=d['contributionCount']; c=colors[0 if n==0 else 1 if n<3 else 2 if n<6 else 3 if n<10 else 4]
        out.append(f'<rect x="{24+x*12}" y="{108+y*12}" width="10" height="10" rx="2" fill="{c}"/>')
txt(24,224,'Most Used Languages · Public repositories',17,'#43FFD1')
total=sum(langs.values())
for i,(name,n) in enumerate(langs.most_common(5)):
    y=250+i*25; pct=n/total*100; txt(24,y,name,12); out.append(f'<rect x="185" y="{y-10}" width="{420*pct/100:.2f}" height="10" rx="3" fill="#43FFD1"/>'); txt(620,y,f'{pct:.1f}%',12)
if not total: txt(24,250,'No public language data available.')
out.append('</svg>'); Path('assets/github-activity.svg').write_text(''.join(out))

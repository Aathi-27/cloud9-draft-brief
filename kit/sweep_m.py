import csv, math, collections, statistics, random, sys
PATH=sys.argv[1]; MIN_GAMES=6; VOCAB=170
ROLES={"top","jng","mid","bot","sup"}
per=collections.defaultdict(list); seen=set()
with open(PATH,newline='',encoding='utf-8',errors='ignore') as fh:
    for row in csv.DictReader(fh):
        pos=(row.get('position') or '').strip().lower()
        if pos not in ROLES: continue
        c=(row.get('champion') or '').strip(); pa=(row.get('patch') or '').strip()
        if not c or not pa: continue
        k=(row['gameid'],row['teamname'],pos)
        if k in seen: continue
        seen.add(k); per[(row['teamname'],pos)].append((row.get('date',''),row['gameid'],pa,c))
order=sorted(((d,g,t,r,p,c) for (t,r),gs in per.items() for (d,g,p,c) in gs), key=lambda x:(x[0],x[1]))
league=collections.defaultdict(collections.Counter); league_n=collections.Counter()
hist=collections.defaultdict(list); MS=[2,5,10,20,40,80]
rec=collections.defaultdict(lambda: collections.defaultdict(list))
for date,gid,team,role,patch,champ in order:
    h=hist[(team,role)]; ip=[c for (p,c) in h if p==patch]
    if len(ip)>=MIN_GAMES:
        tc=collections.Counter(ip); tn=len(ip); lp=(role,patch)
        denom=league_n[lp]+VOCAB if league_n[lp] else VOCAB
        pl=lambda c:(league[lp][c]+1)/denom
        cand=set(league[lp].keys())|set(tc.keys()); win=(team,patch)
        ranked=sorted(cand,key=lambda c:-pl(c))[:5]
        rec[win]['league'].append((-math.log(pl(champ)), 1.0 if champ in ranked else 0.0))
        for m in MS:
            f=lambda c:(tc[c]+m*pl(c))/(tn+m)
            ranked=sorted(cand,key=lambda c:-f(c))[:5]
            rec[win][f'm{m}'].append((-math.log(f(champ)), 1.0 if champ in ranked else 0.0))
    h.append((patch,champ)); lp=(role,patch); league[lp][champ]+=1; league_n[lp]+=1
def wmean(k, key):
    val=rec[k][key]
    if isinstance(val, tuple):
        return val
    return (statistics.mean(x[0] for x in val), statistics.mean(x[1] for x in val))
keys=[k for k in rec if rec[k].get('league')]
print(f"{PATH}: windows {len(keys)}")
base=[wmean(k,'league') for k in keys]
print(f"  league logloss {statistics.mean(x[0] for x in base):.4f}  top5 {statistics.mean(x[1] for x in base)*100:.1f}%")
random.seed(11)
for m in MS:
    key=f'm{m}'; ks=[k for k in keys if rec[k].get(key)]; v=[wmean(k,key) for k in ks]
    dl=[]; dt=[]
    for _ in range(150):
        s=[random.choice(ks) for _ in ks]
        a=[wmean(k,key) for k in s]; b=[wmean(k,'league') for k in s]
        dl.append(statistics.mean(x[0] for x in a)-statistics.mean(x[0] for x in b))
        dt.append(statistics.mean(x[1] for x in a)-statistics.mean(x[1] for x in b))
    dl.sort(); dt.sort()
    print(f"  {key:5s} logloss {statistics.mean(x[0] for x in v):.4f} top5 {statistics.mean(x[1] for x in v)*100:.1f}%  dLL {statistics.mean(dl):+.4f} [{dl[5]:+.4f},{dl[144]:+.4f}]  dT5 {statistics.mean(dt)*100:+.2f}pp [{dt[5]*100:+.2f},{dt[144]*100:+.2f}]")

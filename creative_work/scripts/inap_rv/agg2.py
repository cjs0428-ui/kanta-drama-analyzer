import sys,json
from collections import Counter,defaultdict
m=json.load(open(sys.argv[1])); 
tot=Counter(); per=defaultdict(Counter)
for gid,v in m.items():
    for r in v['review_photos']:
        tot[r['type']]+=1; per[gid][r['type']]+=1
print(tot)
for gid,c in per.items():
    if c.get('Ohouseで購入（国内）') or c.get('その他レビュー'): print(gid,dict(c))
print('--- domestic photo reviews')
for gid,v in m.items():
    for r in v['review_photos']:
        if r['type']=='Ohouseで購入（国内）': print(gid,r['date'],r['star'],r['opt'],r['comment'][:120].replace('\n',' '),r['imgs'])
print('--- videos')
for gid,v in m.items():
    for s in v['styling']:
        if s['video']: print(gid,s['video'],s['tag'],s['url'],s['desc'][:90].replace('\n',' '))

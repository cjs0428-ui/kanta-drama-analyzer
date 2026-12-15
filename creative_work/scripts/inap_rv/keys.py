import sys,json
from collections import Counter
d=json.load(open(sys.argv[1])); it=d['items']; print(d.get('count'),len(it))
c=Counter()
for x in it:
    for k,v in x.items():
        c[(k, type(v).__name__)]+=1
print(c)
vids=[x for x in it if x.get('video') or any('video' in json.dumps(cc).lower() for cc in (x.get('cards') or []))]
print('video items',len(vids)); 
if vids: print(json.dumps(vids[0],ensure_ascii=False)[:800])

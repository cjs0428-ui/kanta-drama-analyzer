import sys,json,glob,os
G={}
for f in sorted(glob.glob(os.path.join(sys.argv[1],'feed*.json'))):
    try: d=json.load(open(f))
    except Exception as e: print(f,e); continue
    print(os.path.basename(f),len(d.get('goods',[])),d.get('totalCount'),d.get('hasNext'))
    for g in d.get('goods',[]): G[g['id']]=g
inap={k:v for k,v in G.items() if 'INAP' in (v['brand']['name']+v['name']).upper()}
print('all',len(G),'inap',len(inap))
from collections import Counter
print(Counter(v['brand']['name'] for v in inap.values()))
print('non-inap brands:',Counter(v['brand']['name'] for k,v in G.items() if k not in inap).most_common(10))
json.dump(sorted(inap.values(),key=lambda g:-(g.get('reviewCount') or 0)),open(sys.argv[2],'w'),ensure_ascii=False,indent=0)

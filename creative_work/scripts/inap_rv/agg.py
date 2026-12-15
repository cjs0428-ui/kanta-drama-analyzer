import sys,json,glob,os
from collections import Counter
base=sys.argv[1]
goods=json.load(open(os.path.join(base,'inap_goods.json')))
rows=[];allrt=Counter();allc=Counter()
samples={}
for g in goods:
    gid=g['id']
    rv=[]
    for f in sorted(glob.glob(f'{base}/api/rv/{gid}_*.json')):
        try: rv+=json.load(open(f)).get('items',[])
        except Exception as e: print('err',f,e)
    # dedupe
    rv=list({r['id']:r for r in rv}.values())
    ss=[]
    for f in sorted(glob.glob(f'{base}/api/ss/{gid}_*.json')):
        try: ss+=json.load(open(f)).get('items',[])
        except Exception as e: print('err',f,e)
    ss=list({s['id']:s for s in ss}.values())
    rt=Counter(r.get('reviewType',{}).get('label') for r in rv); allrt.update(rt)
    oc=Counter(r.get('originalCountry') for r in rv); allc.update(oc)
    photo=[r for r in rv if r.get('cards')]
    jp_photo=[r for r in photo if r.get('originalCountry')=='JP']
    ncards=sum(len(r['cards']) for r in photo)
    ss_img=[s for s in ss if not s.get('video')]
    ss_vid=[s for s in ss if s.get('video')]
    ss_tag=[s for s in ss if s.get('productTag')]
    ss_vid_tag=[s for s in ss_vid if s.get('productTag')]
    rows.append(dict(id=gid,brand=g['brand']['name'],name=g['name'],rc=g.get('reviewCount') or 0,avg=g.get('reviewAvg'),
        rv=len(rv),photo=len(photo),jp_photo=len(jp_photo),cards=ncards,rt=dict(rt),oc=dict(oc),
        ss=len(ss),ss_img=len(ss_img),ss_vid=len(ss_vid),ss_tag=len(ss_tag),ss_vid_tag=len(ss_vid_tag),
        vid_ids=[(s['video']['id'],s['video'].get('duration'),bool(s.get('productTag')),s['landingUrl']) for s in ss_vid]))
    samples[gid]=dict(review_photos=[dict(rid=r['id'],date=r['createdAt'],country=r.get('originalCountry'),type=r.get('reviewType',{}).get('label'),star=r['review'].get('starAvg'),opt=(r.get('optionInfo') or {}).get('explain'),comment=r['review'].get('comment','')[:200],imgs=[c['imageUrl'] for c in r['cards']]) for r in photo],
        styling=[dict(id=s['id'],url=s['landingUrl'],img=s['image']['url'],video=s.get('video'),tag=bool(s.get('productTag')),desc=(s.get('description') or '')[:200]) for s in ss])
json.dump(rows,open(os.path.join(base,'summary.json'),'w'),ensure_ascii=False,indent=1)
json.dump(samples,open(os.path.join(base,'media_index.json'),'w'),ensure_ascii=False,indent=1)
print('reviewType',allrt); print('country',allc)
T=lambda k:sum(r[k] for r in rows)
print('goods',len(rows),'reviews',T('rv'),'photo reviews',T('photo'),'jp photo',T('jp_photo'),'cards',T('cards'),'ss',T('ss'),'ss_vid',T('ss_vid'),'ss_vid_tag',T('ss_vid_tag'),'ss_tag',T('ss_tag'))
print('goods w/ photo review',sum(1 for r in rows if r['photo']),'w/ styling',sum(1 for r in rows if r['ss']), 'w/ tagged vid',sum(1 for r in rows if r['ss_vid_tag']))
for r in sorted(rows,key=lambda r:-(r['photo']*3+r['ss_tag'])):
    print(r['id'],r['brand'][:6],r['name'][:34],'|rc',r['rc'],r['rv'],'|ph',r['photo'],'jp',r['jp_photo'],'cards',r['cards'],'|ss',r['ss'],'tag',r['ss_tag'],'vid',r['ss_vid'],'vtag',r['ss_vid_tag'],r['oc'])

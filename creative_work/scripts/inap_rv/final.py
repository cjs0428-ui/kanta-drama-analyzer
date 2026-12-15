import sys,json,re,os
from collections import Counter
b=sys.argv[1]
m=json.load(open(f'{b}/media_index.json')); S=json.load(open(f'{b}/summary.json')); oc=json.load(open(f'{b}/ph_country.json'))
native=[]; rows=[]
hosts=Counter()
for r in S:
    gid=str(r['id']); v=m[gid]
    dom=[x for x in v['review_photos'] if x['type']=='Ohouseで購入（国内）']
    jp=[];kr=0;blog=[]
    for x in v['styling']:
        hosts[re.sub(r'https?://([^/]+)/.*',r'\1',x['img'])]+=1
        mm=re.search(r'/photo/(\d+)',x['url'])
        if mm:
            c=oc.get(mm.group(1))
            if c=='JP': jp.append(x)
            else: kr+=1
        else: blog.append(x)
    rv_types=Counter(x['type'] for x in v['review_photos'])
    row=dict(id=gid,brand=r['brand'],name=r['name'],reviews=r['rv'],photo_rv=r['photo'],dom_rv_all=r['rt'].get('Ohouseで購入（国内）',0),dom_photo=len(dom),kr_photo=rv_types.get('Ohouseで購入（韓国）',0),other_photo=rv_types.get('その他レビュー',0),
        ss=r['ss'],ss_jp=len(jp),ss_jp_vid=sum(1 for x in jp if x['video']),ss_blog=len(blog),ss_kr=kr,ss_vid=r['ss_vid'])
    rows.append(row)
    for x in dom: native.append(dict(gid=gid,name=r['name'],kind='review',url=f'https://www.ohouse.com/ja-JP/store/goods/{gid}',img=x['imgs'][0],note=f"{x['date']} ★{x['star']} {x['opt']}",text=x['comment']))
    for x in jp: native.append(dict(gid=gid,name=r['name'],kind='styling_jp'+('_video' if x['video'] else ''),url=x['url'],img=x['img'],tag=x['tag'],text=x['desc']))
    for x in blog: native.append(dict(gid=gid,name=r['name'],kind='housetour_blog',url=x['url'],img=x['img'],tag=x['tag'],text=x['desc']))
json.dump(rows,open(f'{b}/table.json','w'),ensure_ascii=False,indent=1)
json.dump(native,open(f'{b}/native_media.json','w'),ensure_ascii=False,indent=1)
print(hosts)
print('native items',len(native),Counter(n['kind'] for n in native))
print('unique native imgs',len({n['img'] for n in native}))
for r in rows:
    if r['dom_photo'] or r['ss_jp'] or r['ss_blog']:
        print(r['id'],r['name'][:30],'| rv',r['reviews'],'dom',r['dom_rv_all'],'domPh',r['dom_photo'],'krPh',r['kr_photo'],'othPh',r['other_photo'],'| ss',r['ss'],'JP',r['ss_jp'],'JPvid',r['ss_jp_vid'],'blog',r['ss_blog'],'KR',r['ss_kr'])

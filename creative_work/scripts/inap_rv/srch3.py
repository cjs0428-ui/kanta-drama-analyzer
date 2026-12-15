import sys,json,re
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
d=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S).group(1))
q=d['props']['pageProps']['dehydratedState']['queries'][0]['state']['data']
print({k:(v if not isinstance(v,(dict,list)) else type(v).__name__) for k,v in q['commerce'].items()})
print(json.dumps(q['commerce']['items'][0],ensure_ascii=False)[:1500])
for it in q['commerce']['items']:
    print(it.get('id'),it.get('brandName') or it.get('brand'),it.get('name') or it.get('title'),it.get('reviewCount'))

import sys,json,re
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S)
d=json.loads(m.group(1))
s=json.dumps(d['props']['pageProps'],ensure_ascii=False)
for k in ['country','Country','locale','language','originalLanguage','translat','region','nation']:
    for mm in re.finditer(r'"[^"]*'+k+r'[^"]*": ?("[^"]*"|\w+)',s):
        print(k,mm.group(0)[:120])

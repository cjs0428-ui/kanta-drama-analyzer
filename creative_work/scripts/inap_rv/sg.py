import sys,json,re
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
d=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S).group(1))
q=d['props']['pageProps']['dehydratedState']['queries'][0]['state']['data']
print({k:(v if not isinstance(v,(dict,list)) else type(v).__name__+str(len(v))) for k,v in q.items()})

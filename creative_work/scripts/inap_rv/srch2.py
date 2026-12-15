import sys,json,re
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
d=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S).group(1))
q=d['props']['pageProps']['dehydratedState']['queries'][0]['state']['data']
def walk(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items(): walk(v,p+'.'+k)
    elif isinstance(o,list):
        print(p,'list',len(o))
        if o: walk(o[0],p+'[0]')
walk(q)

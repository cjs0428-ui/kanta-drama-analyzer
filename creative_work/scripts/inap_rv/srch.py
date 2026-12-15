import sys,json,re
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S)
if not m: print('no next'); sys.exit()
d=json.loads(m.group(1))
s=json.dumps(d,ensure_ascii=False)
print(len(s))
for k in ['INAP','イナピ','이나피','inap']:
    print(k, s.count(k))
# find goods ids with brand
for mm in re.finditer(r'.{0,200}(INAP|イナピ).{0,200}',s):
    print('...',mm.group(0)[:400]); 
    break
qs=d.get('props',{}).get('pageProps',{}).get('dehydratedState',{}).get('queries',[])
for q in qs: print(q.get('queryKey'))

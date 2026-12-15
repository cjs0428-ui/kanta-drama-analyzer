import sys,json,re
h=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
d=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S).group(1))
for q in d['props']['pageProps']['dehydratedState']['queries']:
    k=q['queryKey']; s=json.dumps(q['state'].get('data'),ensure_ascii=False)
    print(k, len(s))
    if 'brand' in s:
        for m in re.finditer(r'"brand[^"]*": \{[^}]{0,300}\}',s): print('  ',m.group(0)[:300]); break
    if 'review' in str(k).lower() or 'styling' in str(k).lower(): print('   ',s[:800])

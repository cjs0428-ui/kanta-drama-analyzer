import sys,re,os,json
out={}
for f in sys.argv[1:]:
    h=open(f,encoding='utf-8',errors='ignore').read()
    m=re.search(r'"originCountry": ?"(\w+)"',h)
    out[os.path.basename(f)[:-5]]=m.group(1) if m else None
print(json.dumps(out))

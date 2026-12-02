import re,json,sys
U='/mnt/user-data/uploads/'
order=['211de944','649cdc1c','be7a8064','4a9cf86c','53c3cc05','95161619','b4997340','dea02265','a6c77ff4','e34bb0cb','c4162ee4','2baf3e60','9da728b1']
obj=re.compile(r'name:\s*"((?:[^"\\]|\\.)*)",\s*eq:\s*"((?:[^"\\]|\\.)*)",\s*prof:\s*(\[[^\]]*\]),\s*echo:\s*(null|\[[^\]]*\])\s*,?\s*(?:Use code with caution\.\s*)?(?:note:\s*\{\s*register:\s*"([^"]*)",\s*modulation:\s*"([^"]*)",\s*tip:\s*"([^"]*)"\s*\})?',re.S)
out=[];seen=set()
def add(n,e,p,x,reg,mod,tip,src,kind='x'):
    k=re.sub(r'\s','',e)
    if k in seen: return
    seen.add(k)
    out.append(dict(n=n,e=e,p=json.loads(p) if isinstance(p,str) else p,x=json.loads(x) if isinstance(x,str) else x,reg=reg or '',mod=mod or '',tip=tip or '',src=src,kind=kind))
for f in order:
    t=open(U+f+'-attachment.txt').read()
    found=0
    for m in obj.finditer(t):
        add(*m.groups(),src=f);found+=1
    # wave 16 bullet format
    for m in re.finditer(r'•\s*(\d+)\.\s*([^"\n]+?)\s*"([^"]+)"\s*\n\s*•\s*eq:\s*(.+)\n\s*•\s*prof:\s*(\[[^\]]*\])\s*\|\s*echo:\s*(null|\[[^\]]*\])',t):
        num,a,b,e,p,x=m.groups(); add(f'{a} {b}',e.strip(),p,x,'','','',f);found+=1
    print(f,found,file=sys.stderr)
# temporal from first file
t=open(U+'211de944-attachment.txt').read()
for m in re.finditer(r'name:\s*"([^"]+)",\s*\n\s*code:\s*"((?:[^"\\]|\\.)*)"',t):
    n,c=m.groups(); out.append(dict(n=n,e=json.loads('"'+c+'"'),p=None,x=None,reg='',mod='',tip='',src='211de944',kind='t'))
print(len(out),file=sys.stderr)
json.dump(out,open('raw.json','w'),indent=0,ensure_ascii=False)

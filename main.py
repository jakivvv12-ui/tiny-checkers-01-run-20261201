import json,os,sys,urllib.error,urllib.request
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh";D=((1,-1),(1,1),(-1,-1),(-1,1));N=0
def post(p,b):
 r=urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
def parse(pos):
 b=[0]*64
 for i,ch in enumerate(pos.split()[0]):
  r=i//4;f=(i%4)*2+r%2;b[r*8+f]={"b":1,"B":2,"w":-1,"W":-2}.get(ch,0)
 return b
def idx(s):return (int(s[1])-1)*8+F.index(s[0])
def inside(r,f):return 0<=r<8 and 0<=f<8
def caps(b,i,p,path,cp,out):
 r,f=divmod(i,8);found=0
 for dr,df in D:
  r1,f1,r2,f2=r+dr,f+df,r+2*dr,f+2*df
  if inside(r2,f2):
   j,k=r1*8+f1,r2*8+f2
   if b[j]*p<0 and b[k]==0:
    found=1;nb=b[:];nb[i]=0;nb[j]=0;cr=abs(p)==1 and r2==(7 if p>0 else 0);nb[k]=p*2 if cr else p
    if cr:out.append((path+(k,),cp+(j,)))
    else:caps(nb,k,p,path+(k,),cp+(j,),out)
 if cp and not found:out.append((path,cp))
def moves(b,s):
 out=[]
 for i,p in enumerate(b):
  if p*s>0:caps(b,i,p,(i,),(),out)
 if out:return out
 for i,p in enumerate(b):
  if p*s>0:
   r,f=divmod(i,8);ds=D if abs(p)==2 else ((s,-1),(s,1))
   for dr,df in ds:
    r1,f1=r+dr,f+df
    if inside(r1,f1) and b[r1*8+f1]==0:out.append(((i,r1*8+f1),()))
 return out
def apply(b,m):
 path,cp=m;nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for j in cp:nb[j]=0
 if abs(p)==1 and path[-1]//8==(7 if p>0 else 0):p*=2
 nb[path[-1]]=p;return nb
def ev(b,s):
 v=0
 for i,p in enumerate(b):
  if p:
   r,f=divmod(i,8);x=305 if abs(p)==2 else 100+(r*6 if p>0 else (7-r)*6)+(5 if 2<=r<=5 and 2<=f<=5 else 0);v+=x if p*s>0 else -x
 return v
def order(ms):return sorted(ms,key=lambda m:(-len(m[1]),m[0]))
def search(b,s,d,a,be):
 global N;N+=1;ms=moves(b,s)
 if not ms:return -100000-d
 if d==0 or N>45000:return ev(b,s)+(len(ms)-len(moves(b,-s)))*3
 best=-10**9
 for m in order(ms):
  x=-search(apply(b,m),-s,d-1,-be,-a)
  if x>best:best=x
  if x>a:a=x
  if a>=be:break
 return best
def envmove(s):
 path=tuple(idx(s[i:i+2]) for i in range(0,len(s),2));cp=[]
 for u,v in zip(path,path[1:]):
  if abs(v//8-u//8)==2:cp.append((u+v)//2)
 return path,tuple(cp)
def choose(pos,legal):
 global N;b=parse(pos);ms=[envmove(x) for x in legal];s=1 if b[ms[0][0][0]]>0 else -1
 depth=9 if sum(1 for p in b if p)<=14 else 8
 best=ms[0];bv=-10**9;a=-10**9
 for m in order(ms):
  N=0;x=-search(apply(b,m),-s,depth-1,-10**9,-a)
  if x>bv:bv=x;best=m
  if x>a:a=x
 return "".join(F[i%8]+str(i//8+1) for i in best[0])
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)

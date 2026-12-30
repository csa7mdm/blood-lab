"""Feed the same plans to both binaries; output must match byte for byte (engine name and runtime aside)."""
import json,random,re,subprocess,sys,tempfile,os
from concurrent.futures import ThreadPoolExecutor
rust,blood,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
rnd=random.Random(20261229); d=tempfile.mkdtemp()
IDS=["Fix","بناء","a\"b","x\\y","é","😀","T"]
def plan():
    k=rnd.choice([1,2,3,5,8,13,25]); files=[f"src/f{i}.cs" for i in range(rnd.choice([2,6,40]))]; t=[]
    for i in range(k):
        o={"id":f"{rnd.choice(IDS)}{i}"}
        for key,p in (("est_tokens",.8),("est_secs",.8)):
            if rnd.random()<p: o[key]=rnd.choice([rnd.randint(0,90000),round(rnd.uniform(0,400),rnd.randint(1,4)),0])
        for key in("read_files","write_files"):
            if rnd.random()<.6: o[key]=[rnd.choice(["","./","SRC/../"])+rnd.choice(files) for _ in range(rnd.randint(0,3))]
        if i and rnd.random()<.4: o["depends_on"]=[t[rnd.randrange(i)]["id"] for _ in range(rnd.randint(1,2))]
        for key in("non_pii","deterministic_local","needs_frontier","needs_local_gpu"):
            if rnd.random()<.25: o[key]=rnd.random()<.7
        t.append(o)
    if rnd.random()<.05: t[0]["depends_on"]=[t[-1]["id"]]
    rnd.shuffle(t)
    s=json.dumps({"tasks":t} if rnd.random()<.5 else t,ensure_ascii=rnd.random()<.5)
    if rnd.random()<.25:                                   # corrupt some inputs
        p=rnd.randrange(len(s)); s=s[:p]+rnd.choice(["",",","}","\\","\"","1e","-","\t"])+s[p+rnd.randint(0,2):]
    return s
src=open("rust/src/main.rs",encoding="utf-8").read()
cases=[(j,["--prefix",p,"--paid-factor",f]) for j in re.findall(r'let json = r#"(.*?)"#',src,re.S) for p in("3000","68410") for f in("0.35","1.0")]
cases+=[(plan(),["--runs",str(rnd.choice([1,7,50,333]))]+(["--prefix",rnd.choice(["0","68410","1234.5"])] if rnd.random()<.5 else [])+(["--paid-factor",rnd.choice(["0","0.35","1"])] if rnd.random()<.4 else [])) for _ in range(n)]
def norm(b): return re.sub(rb'"(engine|runtime_ms)": [^\n]*\n',b'',b).replace(b"\r\n",b"\n")
def one(a):
    i,(j,x)=a; f=os.path.join(d,f"{i}.json"); open(f,"w",encoding="utf-8",newline="").write(j)
    r,b=(subprocess.run([e,f,*x],capture_output=True,timeout=8) for e in(rust,blood))
    os.remove(f)
    return r.returncode, r.returncode==b.returncode and norm(r.stdout)==norm(b.stdout) and norm(r.stderr)==norm(b.stderr),(j,x,r,b)
with ThreadPoolExecutor(4) as p: res=list(p.map(one,enumerate(cases)))
bad=[r for r in res if not r[1]]
print(f"cases {len(res)} accepted {sum(r[0]==0 for r in res)} rejected {sum(r[0]!=0 for r in res)} mismatches {len(bad)}")
for _,_,(j,x,r,b) in bad[:4]:
    print("---",x,j[:300]); print("rust",r.returncode,(r.stderr or norm(r.stdout))[:260]); print("blood",b.returncode,(b.stderr or norm(b.stdout))[:260])
sys.exit(bool(bad))

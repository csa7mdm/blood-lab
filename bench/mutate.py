"""Plant small mechanical bugs in the Rust source, then ask: do the 19 written tests notice? Does the random comparison?
Mutants are picked by a fixed seed, not by hand. Usage: mutate.py <original-exe> <count> <work-dir>"""
import json,os,random,re,shutil,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
orig,count,work=sys.argv[1],int(sys.argv[2]),sys.argv[3]
src=open("rust/src/main.rs",encoding="utf-8").read(); cut=src.index("#[cfg(test)]"); start=src.index("impl Rng {")
OPS=[(" < "," <= "),(" > "," >= "),(" >= "," > "),(" == "," != "),(" && "," || "),(" || "," && "),(" + "," - "),(" - "," + "),(" * "," / "),(" += "," -= "),("true","false"),("false","true"),(".min(",".max("),(".max(",".min("),(".any(",".all("),(".all(",".any(")]
spots=[]
for a,b in OPS:
    for m in re.finditer(re.escape(a),src[start:cut]):
        p=start+m.start(); line=src[src.rfind("\n",0,p)+1:src.find("\n",p)]
        if not line.strip().startswith("//") and "format!" not in line and "eprintln" not in line: spots.append((p,a,b))
random.Random(1230).shuffle(spots)
def one(job):
    slot,items=job; root=os.path.join(work,f"w{slot}"); shutil.rmtree(root,ignore_errors=True); shutil.copytree("rust",root,ignore=shutil.ignore_patterns("target"))
    env={**os.environ,"CARGO_TARGET_DIR":root+"/t","CARGO_PROFILE_RELEASE_OPT_LEVEL":"1","CARGO_PROFILE_RELEASE_LTO":"off","CARGO_PROFILE_RELEASE_CODEGEN_UNITS":"16","CARGO_BUILD_JOBS":"2","PYTHONIOENCODING":"utf-8"}
    exe=root+"/t/release/mizan-dag.exe"; out=[]
    def run(c,t,cwd):
        s=time.time()
        try: rc=subprocess.run(c,cwd=cwd,env=env,capture_output=True,timeout=t).returncode
        except subprocess.TimeoutExpired: rc=-9
        return rc,round(time.time()-s,2)
    for p,a,b in items:
        open(root+"/src/main.rs","w",encoding="utf-8",newline="\n").write(src[:p]+b+src[p+len(a):])
        if run(["cargo","test","--release","--no-run"],120,root)[0]: out.append({"compiles":False}); continue
        t,ts=run(["cargo","test","--release"],25,root); d,ds=run([sys.executable,"-I","bench/diff.py",orig,exe,"300"],40,".")
        ln=src.count("\n",0,p)+1
        out.append({"compiles":True,"line":ln,"code":src.split("\n")[ln-1].strip()[:90],"change":f"{a.strip()} -> {b.strip()}","tests_caught":t!=0,"tests_s":ts,"diff_caught":d!=0,"diff_s":ds})
    return out
K=4; picked=spots[:count]
with ThreadPoolExecutor(K) as ex: res=[r for g in ex.map(one,[(i,picked[i::K]) for i in range(K)]) for r in g]
ok=[r for r in res if r["compiles"]]; T=sum(r["tests_caught"] for r in ok); D=sum(r["diff_caught"] for r in ok)
s={"candidates":len(spots),"picked":len(picked),"compiled":len(ok),"tests_caught":T,"diff_caught":D,"only_tests":sum(r["tests_caught"] and not r["diff_caught"] for r in ok),"only_diff":sum(r["diff_caught"] and not r["tests_caught"] for r in ok),"neither":sum(not r["diff_caught"] and not r["tests_caught"] for r in ok)}
print(json.dumps({"summary":s,"mutants":ok},indent=1,ensure_ascii=False)); print(s,file=sys.stderr)

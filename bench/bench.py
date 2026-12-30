"""Interleaved timings. Args: name=exe ... ; prints JSON. Medians, with min and max."""
import json,re,subprocess,sys,tempfile,time,os,platform,statistics as st
exes=dict(a.split("=",1) for a in sys.argv[1:]); d=tempfile.mkdtemp()
def w(n,o): f=os.path.join(d,n); json.dump(o,open(f,"w")); return f
one=w("one.json",[{"id":"A"}])
mix=w("mix.json",[{"id":f"T{i}","est_tokens":4000+i*311,"est_secs":20+i,"write_files":[f"o{i}"],"read_files":[f"o{i-3}"] if i%4==0 and i>3 else [],"non_pii":i%3==0} for i in range(30)])
big=w("big.json",[{"id":f"T{i}","write_files":[f"o{i%150}"],"read_files":[f"r{i%40}",f"o{(i*7)%150}"]} for i in range(300)])
W={"startup (1 task, 1 run)":(one,1,40),"simulate (30 tasks, 100k runs)":(mix,100000,9),"schedule (300 tasks, 1 run)":(big,1,15)}
out={"machine":platform.processor(),"date":time.strftime("%F"),"results":{}}
for label,(f,runs,reps) in W.items():
    wall={k:[] for k in exes}; inner={k:[] for k in exes}; names=list(exes)
    for i in range(reps+1):
        for k in names[i%len(names):]+names[:i%len(names)]:
            t=time.perf_counter(); r=subprocess.run([exes[k],f,"--runs",str(runs)],capture_output=True); t=(time.perf_counter()-t)*1e3
            assert r.returncode==0,r.stderr
            if i: wall[k].append(t); inner[k].append(float(re.search(rb'runtime_ms": ([\d.]+)',r.stdout)[1]))
    out["results"][label]={k:{"wall_ms":[round(x,2) for x in(st.median(wall[k]),min(wall[k]),max(wall[k]))],"inner_ms":[round(x,2) for x in(st.median(inner[k]),min(inner[k]),max(inner[k]))]} for k in exes}
print(json.dumps(out,indent=1))

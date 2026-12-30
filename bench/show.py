import json,sys,statistics as s
d=json.load(open(sys.argv[1],encoding="utf-8")); print(d["summary"]); m=d["mutants"]
print("median s tests",s.median(x["tests_s"] for x in m),"diff",s.median(x["diff_s"] for x in m))
for x in m:
    if not(x["tests_caught"] and x["diff_caught"]): print("T" if x["tests_caught"] else "-","D" if x["diff_caught"] else "-",x["line"],x["change"],"|",x["code"])

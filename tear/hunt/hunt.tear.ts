import { assert, choice, host, test, type Choice } from "@anomaly/tear/mbt";
import fs from "node:fs"; import os from "node:os"; import path from "node:path";
type Act={ go:string }; const N=["P1","P2"];
class App{ dir=fs.mkdtempSync(path.join(os.tmpdir(),"hunt-")); at:Record<string,string>={}; ws:Record<string,{w:Worker;g:Int32Array;next:()=>Promise<string>}>={};
  async open(){ const L=path.join(this.dir,"x.lock"); if(process.env.SEED){ fs.writeFileSync(L,process.env.SEED==="old"?"999999\nold\n":JSON.stringify({pid:999999,acquiredAt:1,host:os.hostname(),platform:process.platform,nonce:"old"})); fs.utimesSync(L,1,1); } for(const n of N){ const sab=new SharedArrayBuffer(4), q:string[]=[]; let wake:any; const w=new Worker(new URL("./worker.ts",import.meta.url).href);
    w.onmessage=(e:any)=>{ q.push(e.data); wake?.(); }; const next=async()=>{ while(!q.length) await new Promise<void>(r=>{wake=r}); return q.shift()!; };
    this.ws[n]={w,g:new Int32Array(sab),next}; w.postMessage({gate:sab,mod:process.env.HUNT!,dir:this.dir}); this.at[n]=await next(); } return this; }
  async go(n:string){ const x=this.ws[n]; Atomics.add(x.g,0,1); Atomics.notify(x.g,0); return this.at[n]=await x.next(); }
  close(){ for(const x of Object.values(this.ws)) x.w.terminate(); try{fs.rmSync(this.dir,{recursive:true,force:true})}catch{} } }
const app=host<App,Act,string,{at:Record<string,string>}>({ open:()=>new App().open(), act:(a,x)=>a.go(x.go), observe:(a)=>({at:{...a.at}}), close:(a)=>a.close() });
export default test<Act,{},{app:typeof app}>({ id:"two-holders", maxSteps:+(process.env.STEPS??24), hosts:{app}, state:()=>({}), choices:():Choice<Act>[]=>N.map(n=>choice<Act>({go:n})), act(w,a){ w.hosts.app.send(a); },
  check(w){ const h=Object.entries(w.snapshots.app.at).filter(([,v])=>v==="HELD").map(([k])=>k); assert(h.length<2,"one-holder",h.join(" and ")+" both hold the lock"); } });

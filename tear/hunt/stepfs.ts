// Each file-system call waits for the test to say "go", so the test picks how separate processes interleave.
import * as fs from "node:fs";
export const ctl:{ gate?:Int32Array; seen:number; post:(s:string)=>void }={ seen:0, post:()=>{} };
export const at=(op:string)=>{ ctl.post(op); while(Atomics.load(ctl.gate!,0)<=ctl.seen) Atomics.wait(ctl.gate!,0,ctl.seen); ctl.seen++; };
const w=(n:string)=>(...a:any[])=>{ at(n); return (fs as any)[n](...a); };
export const lstatSync=w("lstatSync"),renameSync=w("renameSync"),linkSync=w("linkSync"),readSync=w("readSync"),fstatSync=fs.fstatSync,readlinkSync=fs.readlinkSync;
export const existsSync=w("existsSync"),readFileSync=w("readFileSync"),statSync=w("statSync"),unlinkSync=w("unlinkSync"),openSync=w("openSync"),writeSync=w("writeSync"),closeSync=fs.closeSync,mkdirSync=fs.mkdirSync;
// writeFileSync is open + write + close in the real runtime; other processes can run between them.
export const writeFileSync=(p:any,d:string,o:any)=>{ if(typeof p==="number"){ at("write"); fs.writeSync(p,d); return; } at("writeFileSync:open"); const f=fs.openSync(p,o?.flag??"w"); try{ at("writeFileSync:write"); fs.writeSync(f,d);} finally{ fs.closeSync(f);} };
export const pause=async(_:number)=>{ at("wait"); };

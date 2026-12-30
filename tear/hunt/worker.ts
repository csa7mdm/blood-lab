import { ctl, at } from "./stepfs.ts";
self.onmessage=async(e:any)=>{ const {gate,mod,dir}=e.data; ctl.gate=new Int32Array(gate); ctl.post=(s)=>postMessage(s);
  const { acquire }=await import(mod);
  for(;;){ at("idle"); const rel=await acquire(dir); if(!rel){ at("busy"); continue; } at("HELD"); rel(); } };

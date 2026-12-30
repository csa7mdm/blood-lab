import fs from "node:fs"; import path from "node:path";
export const acquire=async(d:string)=>{ const p=path.join(d,".good"); try{ fs.closeSync(fs.openSync(p,"wx")) }catch(e:any){ if(e.code==="EEXIST"||e.code==="EPERM") return null; throw e } return ()=>fs.unlinkSync(p) };

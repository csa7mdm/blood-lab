// Real separate processes, untouched file calls. "in" is a second, OS-atomic marker: if it already exists, two holders overlap.
import fs from "node:fs"; import path from "node:path";
const [,,mod,dir,ms]=process.argv; const { acquire }=await import(mod); const end=Date.now()+ +ms, m=path.join(dir,"in"); let held=0,overlap=0,err:Record<string,number>={};
while(!fs.existsSync(path.join(dir,"go"))); 
while(Date.now()<end){ let rel:any; try{ rel=await acquire(dir) }catch(e:any){ err[e.code??e.message]=(err[e.code??e.message]??0)+1; continue } if(!rel) continue; held++;
  let mine=false; try{ fs.mkdirSync(m); mine=true }catch(e:any){ if(e.code==="EEXIST") overlap++; } const t=performance.now()+0.3; while(performance.now()<t); if(mine) try{ fs.rmdirSync(m) }catch{} rel(); }
console.log(JSON.stringify({held,overlap,err}));

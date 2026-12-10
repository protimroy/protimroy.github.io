/* Browser adapter for the frozen Python model; input is JSONL, never Python. */
let runtime;
const CDN="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
async function init(){
 if(runtime)return runtime;
 importScripts(CDN+"pyodide.js");
 const p=await loadPyodide({indexURL:CDN});
 const r=await fetch("./ddr2.json");if(!r.ok)throw Error("Model bundle unavailable");
 const bundle=await r.json();
 p.FS.mkdir("/timing_lab");
 for(const [name,source] of Object.entries(bundle.modules))p.FS.writeFile("/timing_lab/"+name,source);
 p.runPython("import sys, io\nsys.path.insert(0, '/timing_lab')\nfrom simulator import run_trace");
 runtime=p;return p;
}
self.onmessage=async e=>{
 try{
  const {trace,initialized}=e.data;
  if(typeof trace!=="string"||trace.length>8*1024*1024||trace.split("\n").length>200000)throw Error("Trace exceeds input limit");
  if(typeof initialized!=="boolean")throw Error("Invalid mode");
  self.postMessage({progress:"Loading Python runtime and validated device model…"});
  const p=await init();self.postMessage({progress:"Executing pin trace…"});
  p.globals.set("_trace",trace);p.globals.set("_initialized",initialized);
  const output=p.runPython("sink = io.StringIO()\nrc = run_trace(io.StringIO(_trace), sink, initialized=_initialized)\nsink.getvalue()");
  const rows=output.trim().split("\n").filter(Boolean).map(JSON.parse);
  if(!rows.length)throw Error("Empty trace");
  self.postMessage({rows,status:rows.at(-1).error?"error":"pass"});
 }catch(e){self.postMessage({error:String(e.message||e)})}
};

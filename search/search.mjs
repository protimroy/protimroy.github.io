const feeds = [
  ["home","/search-index.json"],
  ["research","/pro-log/search-index.json"],
  ["engineering","/engineering-log/search-index.json"]
];
const $=id=>document.getElementById(id);
const norm=s=>String(s||"").normalize("NFKC").toLocaleLowerCase("en");
const terms=s=>[...new Set(norm(s).match(/[\p{L}\p{N}_-]+/gu)||[])].slice(0,16);
function validURL(value){
  try { const u=new URL(value,location.origin); return u.origin===location.origin || u.origin==="https://www.protimroy.com" ? u.pathname : null; } catch {return null;}
}
const limit=30;
let docs=[], failures=[], ready=false;
const params=new URLSearchParams(location.search);
$("query").value=params.get("q")||"";
$("scope").value=["home","research","engineering"].includes(params.get("scope"))?params.get("scope"):"all";
function render(){
  const q=$("query").value.trim(),scope=$("scope").value,t=terms(q);
  $("results").replaceChildren();
  if(!ready)return;
  const warning=failures.length?" Some collections could not be loaded: "+failures.join(", ")+".":"";
  if(!t.length){$("status").textContent=docs.length+" public pages available."+warning;return;}
  const hits=docs.filter(d=>scope==="all"||d.scope===scope).map(d=>{
    const title=norm(d.title),desc=norm(d.description),body=norm(d.text);
    if(!t.every(x=>title.includes(x)||desc.includes(x)||body.includes(x)))return null;
    let score=t.reduce((s,x)=>s+(title.includes(x)?12:0)+(desc.includes(x)?5:0)+(body.includes(x)?1:0),0);
    if(title.includes(norm(q)))score+=16;
    return {d,score};
  }).filter(Boolean).sort((a,b)=>b.score-a.score||a.d.title.localeCompare(b.d.title));
  $("status").textContent=hits.length+" matching page"+(hits.length===1?"":"s")+(hits.length>limit?" (first "+limit+" shown)":"")+"."+warning;
  for(const {d} of hits.slice(0,limit)){
    const li=document.createElement("li"), h=document.createElement("h2"), a=document.createElement("a");
    a.href=validURL(d.url);a.textContent=d.title;h.append(a);li.append(h);
    const label=document.createElement("div");label.className="collection";label.textContent=d.collection;li.append(label);
    const p=document.createElement("p");
    const body=String(d.text||"").replace(/\s+/g," "), match=norm(body).indexOf(t[0]),start=Math.max(0,match-80);
    p.textContent=match>=0?(start?"…":"")+body.slice(start,start+230)+(body.length>start+230?"…":""):(d.description||"");li.append(p);
    const md=document.createElement("a");md.href=validURL(d.markdown);md.textContent="Text version";li.append(md);$("results").append(li);
  }
}
$("search-form").addEventListener("submit",e=>{e.preventDefault();const p=new URLSearchParams();if($("query").value.trim())p.set("q",$("query").value.trim());if($("scope").value!=="all")p.set("scope",$("scope").value);history.replaceState(null,"",location.pathname+(p.size?"?"+p:""));render();});
$("scope").addEventListener("change",()=>render());
const loaded=await Promise.allSettled(feeds.map(async ([scope,url])=>{
  const r=await fetch(url,{credentials:"same-origin"});if(!r.ok)throw Error("HTTP "+r.status);
  const j=await r.json();if(j.schema_version!==1||!Array.isArray(j.pages))throw Error("Invalid index");
  return j.pages.filter(d=>typeof d.title==="string"&&validURL(d.url)&&validURL(d.markdown)).map(d=>({...d,scope,collection:j.site}));
}));
loaded.forEach((x,i)=>{if(x.status==="fulfilled")docs.push(...x.value);else failures.push(feeds[i][0]);});
docs=[...new Map(docs.map(d=>[d.url,d])).values()];ready=true;render();

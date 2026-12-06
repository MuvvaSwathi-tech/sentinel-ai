import { useEffect, useState } from "react";
import { Activity, AlertTriangle, Bot, CheckCircle2, CircleDot, Clock3, Database, RefreshCw, ShieldCheck, Siren, Zap } from "lucide-react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
type Incident = { id:string; title:string; description:string; service_name:string; severity:string; status:string; started_at:string; event_ids:string[]; detection_reason:string|null; investigation:any; approval_status:string; remediation_status:string; verification:any };
async function request(path:string, method="GET") {
  const response = await fetch(API + path, { method, headers: {"Content-Type":"application/json"} });
  const data = await response.json().catch(()=>({}));
  if (!response.ok) throw new Error(data.detail || response.statusText);
  return data;
}
export default function App() {
  const [incidents,setIncidents]=useState<Incident[]>([]);
  const [selected,setSelected]=useState<Incident|null>(null);
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState("");
  const refresh=async()=>{ try { const rows=await request("/incidents"); setIncidents(rows); if(selected){setSelected(rows.find((x:Incident)=>x.id===selected.id)||null);} } catch(e){setMessage((e as Error).message);} };
  useEffect(()=>{refresh(); const timer=setInterval(refresh,8000); return ()=>clearInterval(timer);},[]);
  const act=async(path:string)=>{ if(!selected)return; setBusy(true); setMessage(""); try{const result=await request(path,"POST");setMessage(result.message||"Workflow updated.");await refresh();const latest=await request("/incidents/"+selected.id);setSelected(latest);}catch(e){setMessage((e as Error).message);}finally{setBusy(false);} };
  const runDetection=async()=>{setBusy(true);try{const result=await request("/detection/run","POST");setMessage(result.message+" · "+result.incidents_created+" new incidents");await refresh();}catch(e){setMessage((e as Error).message);}finally{setBusy(false);}};
  const investigate=()=>act("/incidents/"+selected!.id+"/investigate");
  const approve=()=>act("/incidents/"+selected!.id+"/approve");
  const remediate=()=>act("/incidents/"+selected!.id+"/remediate");
  const verify=()=>act("/incidents/"+selected!.id+"/verify");
  const count=(status:string)=>incidents.filter(i=>i.status===status).length;
  return <div className="shell">
    <aside className="sidebar"><div className="brand"><div className="brand-mark"><ShieldCheck size={22}/></div><div><b>SentinelAI</b><small>INCIDENT COMMAND</small></div></div>
      <div className="nav-label">WORKSPACE</div><div className="nav active"><Activity size={17}/> Overview</div><div className="nav"><Siren size={17}/> Incidents <span>{incidents.length}</span></div><div className="nav"><Bot size={17}/> AI Investigation</div>
      <div className="side-bottom"><div className="live-dot"/> API connection <b>LOCAL</b><small>Human approval required for remediation</small></div>
    </aside>
    <main className="main"><header><div><div className="eyebrow">OPERATIONS / OVERVIEW</div><h1>Incident command center</h1><p>Detect, investigate and safely resolve service disruptions.</p></div><button className="primary" onClick={runDetection} disabled={busy}><RefreshCw size={16}/> Run detection</button></header>
      <section className="metrics">
        <div className="metric"><span>All incidents</span><strong>{incidents.length}</strong><small><CircleDot size={13}/> Tracked events</small></div>
        <div className="metric"><span>Open incidents</span><strong>{count("open")+count("investigating")}</strong><small><AlertTriangle size={13}/> Need attention</small></div>
        <div className="metric"><span>Investigating</span><strong>{count("investigating")}</strong><small><Bot size={13}/> AI analysis</small></div>
        <div className="metric"><span>Resolved</span><strong>{count("resolved")}</strong><small><CheckCircle2 size={13}/> Recovery state</small></div>
      </section>
      {message&&<div className="notice">{message}</div>}
      <section className="content-grid"><div className="panel"><div className="panel-head"><div><h2>Active incidents</h2><p>Latest detected service issues</p></div><button className="ghost" onClick={refresh}><RefreshCw size={15}/> Refresh</button></div>
        {incidents.length===0?<div className="empty"><Database size={28}/><b>No incidents yet</b><span>Send telemetry and run detection to populate this view.</span></div>:<div className="incident-list">{incidents.map(i=><button key={i.id} className={"incident-row "+(selected?.id===i.id?"chosen":"")} onClick={()=>setSelected(i)}><div className={"severity "+i.severity}>{i.severity==="critical"?"!":"•"}</div><div className="incident-copy"><b>{i.title}</b><span>{i.service_name} · {i.event_ids?.length||0} linked events</span><small><Clock3 size={12}/> {new Date(i.started_at).toLocaleString()}</small></div><div className="row-state">{i.status}</div></button>)}</div>}
      </div>
      <div className="panel detail"><div className="panel-head"><div><h2>Investigation workspace</h2><p>Evidence, AI findings and approval</p></div><Bot size={19}/></div>
        {!selected?<div className="empty"><Siren size={28}/><b>Select an incident</b><span>Choose an incident to inspect its timeline and investigation.</span></div>:<><div className="selected-title"><span className={"pill "+selected.severity}>{selected.severity}</span><h3>{selected.title}</h3><p>{selected.description}</p></div>
          <div className="workflow"><div className="step"><span>01</span><div><b>AI investigation</b><small>{selected.investigation?"Completed":"Awaiting analysis"}</small></div></div><div className="step"><span>02</span><div><b>Human approval</b><small>{selected.approval_status}</small></div></div><div className="step"><span>03</span><div><b>Remediation</b><small>{selected.remediation_status}</small></div></div><div className="step"><span>04</span><div><b>Recovery verification</b><small>{selected.verification?.status||"Not run"}</small></div></div></div>
          {selected.investigation&&<div className="finding"><label>ROOT-CAUSE HYPOTHESIS</label><p>{selected.investigation.root_cause?.hypothesis||"No hypothesis available"}</p><small>Confidence: {selected.investigation.root_cause?.confidence||"unknown"} · Hypothesis, not confirmed fact</small>{(selected.investigation.root_cause?.evidence||[]).map((x:string,n:number)=><div className="evidence" key={n}>↳ {x}</div>)}</div>}
          <div className="actions"><button onClick={investigate} disabled={busy}><Bot size={15}/> Investigate</button><button onClick={approve} disabled={busy||!selected.investigation||selected.approval_status==="approved"}><ShieldCheck size={15}/> Approve</button><button onClick={remediate} disabled={busy||selected.approval_status!=="approved"||selected.remediation_status==="simulated"}><Zap size={15}/> Simulate fix</button><button onClick={verify} disabled={busy||selected.remediation_status!=="simulated"||selected.status==="resolved"}><CheckCircle2 size={15}/> Verify recovery</button></div>
        </>}
      </div></section>
      <footer><span><span className="live-dot"/> Local simulation environment</span><span><ShieldCheck size={13}/> No production changes are executed</span></footer>
    </main>
  </div>;
}

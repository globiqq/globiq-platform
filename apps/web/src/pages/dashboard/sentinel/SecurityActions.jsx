import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useCallback, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { base } from './data.js'
import { Dialog } from '../team/teamParts.jsx'
import Icon from '../../../components/common/Icon.jsx'

import { loadList } from './storage.js'
function storeList(key, items) {
  localStorage.setItem(key, JSON.stringify(items))
}
function record(action, resource, category) {
  const entry = ['Mohamed Ragab', action, resource, category, new Date().toLocaleString()]
  storeList('sx-audit', [entry, ...loadList('sx-audit')])
}
export function SecurityActions({documents}) {
  const [blocking, setBlocking] = useState(false)
  const closeBlock=useCallback(()=>setBlocking(false),[])
  const [entity,setEntity] = useState('')
  const [feedback,setFeedback] = useState('')
  const issues = documents.filter(row => row[5] !== 'Verified')
  function scan() {
    const summary = documents.length+' monitored records reviewed · '+issues.length+' integrity issues'
    setFeedback(summary)
    record('Reviewed monitored document statuses',summary,'Security')
  }
  function block(event) {
    event.preventDefault()
    const name=entity.trim()
    if (!name) return
    const blocked=loadList('sx-blocked')
    if (!blocked.some(item => item.toLowerCase()===name.toLowerCase())) {
      storeList('sx-blocked',[...blocked,name])
      record('Blocked a watchlist entity',name,'Security')
    }
    setFeedback(name+' is on the local block list.')
    setBlocking(false)
    setEntity('')
  }
  function report() {
    const content=['SentinelX Security Report',new Date().toLocaleString(),...documents.map(r=>r[0]+' — '+r[5]+' — '+r[6])].join('\n')
    const url=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}))
    const link=document.createElement('a')
    link.href=url;link.download='SentinelX-security-report.txt';link.click()
    setTimeout(()=>URL.revokeObjectURL(url),1000)
    record('Generated security report','Monitored documents','Compliance')
  }
  return <><div className="sx-actions"><h3>Quick Actions</h3>
    <Link to={base+'/policies?create=1'}><Icon name="plus" size={18}/> Create Rule</Link>
    <button onClick={scan}><Icon name="layers" size={20}/>Run Security Scan</button><button onClick={()=>setBlocking(true)}><Icon name="shieldPlus" size={20}/>Block Entity</button><button onClick={report}><Icon name="fileText" size={20}/>Generate Report</button>
  </div>{feedback && <p role="status">{feedback}</p>}
  {blocking && <Dialog title="Block Entity" onClose={closeBlock}><form onSubmit={block}><label>Entity name <input required value={entity} onChange={e=>setEntity(e.target.value)}/></label><button>Block Entity</button></form></Dialog>}</>
}

export function InvestigationActions({row,onUpdate}) {
  const [dialog,setDialog]=useState('')
  const closeDialog=useCallback(()=>setDialog(''),[])
  const [name,setName]=useState('')
  const [result,setResult]=useState('')
  function submit(event) {
    event.preventDefault()
    if(dialog==='Assign Investigation') onUpdate(6,name)
    if(dialog==='Escalate Alert') onUpdate(5,'Escalated')
    if(dialog==='Create Task') {
      const task={id:crypto.randomUUID(),title:name.trim(),meta:row[0],priority:'High',who:row[6],role:'Investigator',initials:row[6].split(' ').map(w=>w[0]).join(''),due:'Due Today',dueTone:'maroon',status:'Not Started',done:false}
      storeList('sx-tasks',[...loadList('sx-tasks'),task])
    }
    record(dialog,row[0]+' · '+name,'Security')
    setResult(dialog==='Create Task'?'Task added to My Tasks.':dialog==='Escalate Alert'?'Alert escalated.':'Investigation assigned to '+name+'.')
    setDialog('')
  }
  return <div className="sx-workflow"><div className="sx-actions">
    <button disabled={row[5]==='Resolved'} onClick={()=>{onUpdate(5,'Resolved');record('Resolved alert',row[0],'Security')}}>Mark as Resolved</button>
    {['Assign Investigation','Create Task','Escalate Alert'].map(label=><button key={label} onClick={()=>{setDialog(label);setName(label==='Assign Investigation'?row[6]:label==='Create Task'?'Review '+row[0]:'')}}>{label}</button>)}
  </div>{result && <p role="status">{result} <Link to="/dashboard/tasks">My Tasks</Link></p>}
  {dialog && <Dialog title={dialog} onClose={closeDialog}><form onSubmit={submit}><label>{dialog==='Assign Investigation'?'Investigator':dialog==='Create Task'?'Task title':'Escalation reason'}
    {dialog==='Assign Investigation'?<StyledSelect value={name} onChange={e=>setName(e.target.value)}>{['Amina Hassan','Mostafa Khaled','Youssef Salem'].map(v=><option key={v}>{v}</option>)}</StyledSelect>:<input required value={name} onChange={e=>setName(e.target.value)}/>}</label><button>{dialog}</button></form></Dialog>}</div>
}

export function VerifyFiles() {
  const input=useRef(null)
  const [results,setResults]=useState([])
  const [busy,setBusy]=useState(false)
  function choose(multiple) {
    input.current.multiple=multiple
    input.current.click()
  }
  async function verify(event) {
    const files=Array.from(event.target.files || [])
    event.target.value=''
    setBusy(true)
    const known=new Map(loadList('sx-file-baselines'))
    const checks=[]
    try {
      for(const file of files) {
        const digest=await crypto.subtle.digest('SHA-256',await file.arrayBuffer())
        const hash=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('')
        const baseline=known.get(file.name)
        const status=baseline ? (baseline===hash?'Verified':'Hash mismatch') : 'Baseline recorded'
        if(!baseline) known.set(file.name,hash)
        checks.push([file.name,status,hash])
        record(status,file.name,'Security')
      }
      storeList('sx-file-baselines',[...known])
    } catch {checks.push(['Verification failed','Please select the file again.',''])}
    setResults(checks)
    setBusy(false)
  }
  return <><button disabled={busy} onClick={()=>choose(false)}>Verify Document</button><button disabled={busy} onClick={()=>choose(true)}>Bulk Verify</button><button disabled={busy} onClick={()=>choose(true)}>Re-scan</button>
    <input ref={input} type="file" hidden onChange={verify}/>
    {results.length>0 && <div className="sx-check-results" role="status">{results.map(([file,status,hash])=><p key={file}>{file} · <strong>{status}</strong> <code>{hash}</code></p>)}</div>}
  </>
}

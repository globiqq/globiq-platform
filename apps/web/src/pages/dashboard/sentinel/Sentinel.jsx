import { useState } from 'react'
import { Link, Navigate, useLocation, useSearchParams } from 'react-router-dom'
import Icon from '../../../components/common/Icon.jsx'
import coverageMap from './coverage-map.png'
import { PageHead, Panel, StatRow } from '../parts.jsx'
import { base, datasets, metrics, pages } from './data.js'
import { SecurityActions, InvestigationActions, VerifyFiles } from './SecurityActions.jsx'
import { loadList } from './storage.js'
import './sentinel.css'

function saved(key, initial) {
  try { return JSON.parse(localStorage.getItem(key)) ?? initial } catch { return initial }
}
function Lines({items}) {
  return <ul className="sx-lines">{items.map(item => <li key={item}>{item}</li>)}</ul>
}
function Overview({documents}) {
  return <>
    <SecurityActions documents={documents}/>
    <div className="sx-grid">
      <Panel icon="layers" title="Risk Summary"><div className="sx-risk"><div>{[['Document Fraud',42],['Unusual Trade Flow',28],['Data Tampering',18],['Compliance Violation',12]].map(([name,value])=><p key={name}>{name}<progress max="50" value={value}/><strong>{value}%</strong></p>)}</div><div className="sx-gauge"><strong>92<small>/100</small></strong><b>Risk Score</b><span>Low Risk</span></div></div></Panel>
      <Panel icon="bell" title="Recent Alerts" link={{label:'View All',to:base+'/alerts'}}><ul className="sx-alert-list">{[
        ['Suspicious Document Pattern','INV-88421','2 min ago','High','alert'],
        ['Unusual Trade Flow','TC-1024','15 min ago','Medium','alert'],
        ['Watchlist Match','SUP-7731','1 hour ago','Info','info'],
        ['Risk Cleared','INV-88297','2 hours ago','Resolved','checkCircle'],
      ].map(([title,id,time,status,icon])=><li key={id}><Icon name={icon} size={26}/><span><strong>{title}</strong><small>{id}</small></span><time>{time}</time><b className="sx-tag" data-status={status}>{status}</b></li>)}</ul></Panel>
      <Panel icon="shieldPlus" title="Security Coverage"><div className="sx-coverage"><div className="sx-score"><strong>100%</strong>Compliance</div><Lines items={['UCP 600','ISBP 821','OFAC Sanctions','EU Sanctions','Internal Security Policy']}/><img src={coverageMap} alt=""/></div></Panel>
      <Panel icon="layers" title="Recent Security Activity" link={{label:'View Full Log',to:base+'/activity'}}><Lines items={['Security rule updated: Document Validation Discrepancy · 10:24 AM','Risk scan completed · 12 documents analyzed · 09:52 AM','New alert generated: Unusual Trade Flow (TC-1024) · 09:17 AM']}/></Panel>
    </div></>
}
function Details({row,onUpdate}) {
  const key='sx-notes-'+row[0]
  const [notes,setNotes]=useState(()=>saved(key,['Mostafa Khaled · Initial review shows changes in the invoice amount and item description.','Amina Hassan · Please verify the document source with the supplier.']))
  const [draft,setDraft]=useState('')
  const invoice=row[0]==='ALR-88421'
  return <div className="sx-grid sx-detail-grid">
    <Panel className="sx-summary" icon="shieldPlus" title={invoice?'Suspicious Document Pattern':row[1]}><Lines items={[row[0]+' · '+row[3],row[2]+' severity · '+row[5],'Assigned to '+row[6],invoice?'Invoice INV-88421 shows unusual structure and possible changes compared with the related packing list and purchase order.':row[1]+' detected in '+row[3]]}/></Panel>
    <Panel icon="clock" className="sx-timeline" title="Timeline / Activity" link={{label:"View Full History",to:base+"/activity"}}><Lines items={['Alert created · '+row[4],'Auto analysis completed','Assigned for investigation · '+row[6],row[5]]}/></Panel>
    {invoice && <><Panel icon="layers" title="Affected Documents"><Lines items={['INV-88421_v3.pdf · Invoice · 1.8 MB','PackingList_PL-1024.pdf · Packing list · 1.7 MB','PO-7783.pdf · Purchase order · 1.2 MB']}/></Panel>
    <Panel icon="briefcase" title="Related Trade Case"><Lines items={['TC-1024 · Import of Industrial Equipment','BlueWave Trading · Shanghai → Alexandria','USD 245,000 · Document Review']}/></Panel></>}
    <Panel className="sx-stakeholders" icon="users" title="Related Stakeholders"><Lines items={['Amina Hassan · Case Owner','Mostafa Khaled · Investigator','Youssef Salem · Reviewer']}/></Panel>
    <Panel className="sx-response" icon="shieldPlus" title="Recommended Response"><Lines items={['Request an original copy from the supplier for verification.','Review the document checksum and metadata.','Place the trade case on hold until verification is complete.']}/></Panel>
    <InvestigationActions row={row} onUpdate={onUpdate}/>
    <Panel className="sx-notes" icon="list" title="Investigation Notes"><Lines items={notes}/><form onSubmit={e=>{e.preventDefault();if(!draft.trim())return;const next=[...notes,'Mohamed Ragab · '+draft.trim()];localStorage.setItem(key,JSON.stringify(next));setNotes(next);setDraft('')}}><input aria-label="Investigation note" placeholder="Add an investigation note…" value={draft} onChange={e=>setDraft(e.target.value)}/><button>Add Note</button></form></Panel>
  </div>
}
function Builder({policy,onSave}) {
  const key='sx-rule-'+(policy?.[0] || 'integrity')
  const initial={enabled:policy ? policy[2]==='Enforced':true,condition:policy?'Shipment value ≥ USD 100,000':'Document checksum is changed',action:policy?'Require enhanced compliance review':'Create a high-priority alert'}
  const [rule,setRule]=useState(()=>saved(key,initial))
  const [message,setMessage]=useState('')
  const [step,setStep]=useState(0)
  const field=(name,value)=>{setRule({...rule,[name]:value});setMessage('')}
  return <Panel icon="settings" title={policy?'Policy Builder':'Integrity Check Rule'}><div className="sx-builder"><nav aria-label="Builder sections">{[policy?'Policy Details':'Rule Details','Conditions (If)','Actions (Then)'].map((label,i)=><button key={label} aria-pressed={step===i} onClick={()=>setStep(i)}>{label}</button>)}</nav><div><h4>{policy?'Editing Policy: '+policy[0]:'Editing Rule: Detect Document Tampering'}</h4><form onSubmit={e=>{e.preventDefault();localStorage.setItem(key,JSON.stringify(rule));onSave?.(rule.enabled);setMessage('Changes saved')}}>
    <label hidden={step===2}>If <input required value={rule.condition} onChange={e=>field('condition',e.target.value)}/></label>
    <label hidden={step===1}>Then <input required value={rule.action} onChange={e=>field('action',e.target.value)}/></label>
    <label><input type="checkbox" checked={rule.enabled} onChange={e=>field('enabled',e.target.checked)}/> Active</label>
    {!policy && <fieldset><legend>Notify</legend>{['Case Owner','Compliance Lead'].map(person=><label key={person}><input type="checkbox" checked={(rule.recipients || ['Case Owner','Compliance Lead']).includes(person)} onChange={e=>{const recipients=rule.recipients || ['Case Owner','Compliance Lead'];field('recipients',e.target.checked?[...recipients,person]:recipients.filter(v=>v!==person))}}/>{person}</label>)}</fieldset>}
    <button type="button" onClick={()=>{setRule(saved(key,initial));setMessage('Changes discarded')}}>Cancel</button><button>Save Changes</button><span role="status">{message}</span>
  </form></div></div></Panel>
}
function inDateRange(label, period) {
  if (period === 'All Time' || label.startsWith('Today')) return true
  if (label.startsWith('Yesterday')) return period !== 'Today'
  const date = new Date(label)
  const first = new Date()
  first.setHours(0, 0, 0, 0)
  if (period === 'Last 7 Days') first.setDate(first.getDate() - 6)
  return date >= first && date <= new Date()
}
function Listing({slug,rows,update,append}) {
  const {title,headers}=datasets[slug]
  const [query,setQuery]=useState('')
  const [filter,setFilter]=useState('')
  const [user,setUser]=useState('')
  const [action,setAction]=useState('')
  const [period,setPeriod]=useState('Last 7 Days')
  const [panel,setPanel]=useState('Alert Details')
  const [index,setIndex]=useState(slug==='policies'?2:0)
  const [params]=useSearchParams()
  const [creating,setCreating]=useState(slug==='policies' && params.has('create'))
  const [name,setName]=useState('')
  function addRecord(event) {
    event.preventDefault()
    if (!name.trim()) return
    const date=new Date().toLocaleString()
    const record=slug==='alerts'
      ? ['ALR-'+Date.now(),name.trim(),'Medium','Document Agent',date,'Open','Mohamed Ragab']
      : [name.trim(),'Data Security','Paused','All Documents','0%',date]
    append(record)
    setIndex(rows.length)
    setName('')
    setCreating(false)
  }
  const column={alerts:5,activity:3,integrity:5,policies:2}[slug]
  const row=rows[index]
  const visible=rows.filter(r=>(slug!=='activity' || ((!user || r[0]===user) && (!action || r[1]===action) && inDateRange(r[4],period))) && (!filter || r[column]===filter) && r.join(' ').toLowerCase().includes(query.toLowerCase()))
  function download(){
    const csv=[headers,...visible].map(r=>r.map(v=>'"'+v.replaceAll('"','""')+'"').join(',')).join('\r\n')
    const url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}))
    const a=document.createElement('a');a.href=url;a.download=slug+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
  }
  return <><div className="sx-actions"><h3>{slug==='activity'?'Filters':'Quick Actions'}</h3>
    {slug==='activity' && <>
      <select aria-label="Date range" value={period} onChange={e=>setPeriod(e.target.value)}><option>Last 7 Days</option><option>Today</option><option>All Time</option></select>
      <select aria-label="User" value={user} onChange={e=>setUser(e.target.value)}><option value="">All Users</option>{[...new Set(rows.map(r=>r[0]))].map(v=><option key={v}>{v}</option>)}</select>
      <select aria-label="Action" value={action} onChange={e=>setAction(e.target.value)}><option value="">All Actions</option>{[...new Set(rows.map(r=>r[1]))].map(v=><option key={v}>{v}</option>)}</select>
    </>}
    {slug==='integrity' && <VerifyFiles/>}
    {slug==='alerts' && <><Link to={base+'/details?id='+row[0]}>Investigate</Link><button onClick={()=>update(index,5,'Resolved')}>Mark as Resolved</button></>}
    {['policies','alerts'].includes(slug) && <button onClick={()=>setCreating(true)}>Create {slug==='alerts'?'Alert':'Policy'}</button>}
    {slug==='policies' && <>
      <button onClick={()=>{append([row[0]+' (copy)',...row.slice(1)]);setIndex(rows.length)}}>Duplicate</button>
      <button onClick={()=>update(index,2,'Paused')}>Pause</button>
      <button onClick={()=>update(index,2,'Enforced')}>Enable</button>
    </>}
    <button onClick={download}>Export Report</button>
    <input type="search" aria-label={'Search '+title} placeholder={'Search '+title.toLowerCase()+'…'} value={query} onChange={e=>setQuery(e.target.value)}/>
    <select aria-label={headers[column]} value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All {headers[column]}</option>{Array.from(new Set(rows.map(r=>r[column]))).map(v=><option key={v}>{v}</option>)}</select></div>
    {creating && <form onSubmit={addRecord}><input autoFocus required aria-label="Name" placeholder="Name" value={name} onChange={e=>setName(e.target.value)}/><button>Create</button><button type="button" onClick={()=>setCreating(false)}>Cancel</button></form>}
    <Panel icon="list" title={title}>
      {slug==='alerts' && <div className="sx-status-tabs" aria-label="Alert status">{['','Open','In Progress','Resolved'].map(status=><button key={status} aria-pressed={filter===status} onClick={()=>setFilter(status)}>{status || 'All Alerts'}</button>)}</div>}<div className="sx-scroll"><table><thead><tr>{headers.map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{visible.map(r=><tr key={r.join('|')} className={r===row && ['alerts','policies'].includes(slug)?'selected':''}>{r.map((v,i)=><td key={i}>{i===0 && ['alerts','policies'].includes(slug)?<button onClick={()=>setIndex(rows.indexOf(r))}>{v}</button>:i===column?<span className="sx-tag" data-status={v}>{v}</span>:slug==='alerts' && i===2?<span className="sx-tag" data-status={v}>{v}</span>:v}</td>)}</tr>)}</tbody></table>{!visible.length && <p>No matching records.</p>}</div></Panel>
    {slug==='alerts' && <div className="sx-alert-preview"><nav aria-label="Alert information">{['Alert Details','Related Events','Affected Resources','Investigation','Resolution'].map(label=><button key={label} aria-pressed={panel===label} onClick={()=>setPanel(label)}>{label}</button>)}</nav><Panel icon="shieldPlus" title={row[0]+' · '+row[1]}><dl className="sx-facts">{[['Severity',row[2]],['Affected System',row[3]],['Detected At',row[4]],['Assigned To',row[6]]].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>
      {panel==='Related Events' && <p>Alert created · {row[4]} · {row[3]}</p>}
      {panel==='Affected Resources' && <p>{row[3]}{row[0]==='ALR-88421' && ' · BlueWave Trading · TC-1024 · Invoice INV-88421 (v3)'}</p>}
      {panel==='Investigation' && <p>Assigned to {row[6]} · {row[5]}</p>}
      {panel==='Resolution' && <button disabled={row[5]==='Resolved'} onClick={()=>update(index,5,'Resolved')}>Mark as Resolved</button>}
      {panel==='Alert Details' && row[0]==='ALR-88421' && <p>A potential document modification was detected in invoice INV-88421. Review the changes to key values and metadata against the original version.</p>}<Link to={base+'/details?id='+row[0]}>View Alert Details →</Link></Panel></div>}
    {slug==='integrity' && <Builder/>}
    {slug==='policies' && <Builder key={row[0]} policy={row} onSave={enabled=>update(index,2,enabled?'Enforced':'Paused')}/>}
  </>
}
export default function Sentinel() {
  const {pathname}=useLocation()
  const [params]=useSearchParams()
  const slug=pathname.slice(base.length).replace(/^\/|\/$/g,'')
  const page=pages.find(p=>p[0]===slug)
  const [changes,setChanges]=useState(()=>saved('sx-changes',{}))
  const [extra,setExtra]=useState(()=>saved('sx-extra',{}))
  if(!page) return <Navigate to={base} replace/>
  const dataset=slug==='details'?'alerts':slug
  const rows=datasets[dataset]?.rows.concat(extra[dataset] || []).map((r,i)=>r.map((v,j)=>changes[[dataset,i,j].join(':')]??v))
  if(dataset==='activity') rows.unshift(...loadList('sx-audit'))
  const update=(i,j,value)=>{const next={...changes,[[dataset,i,j].join(':')]:value};localStorage.setItem('sx-changes',JSON.stringify(next));setChanges(next)}
  const append=record=>{
    const next={...extra,[dataset]:[...(extra[dataset] || []),record]}
    localStorage.setItem('sx-extra',JSON.stringify(next))
    setExtra(next)
  }
  const index=Math.max(0,rows?.findIndex(r=>r[0]===params.get('id'))??0)
  const words=page[1].split(' ')
  return <div className="sx"><PageHead titleA={words[0]} titleB={words.slice(1).join(' ')} text={page[2]}/>
    {metrics[slug] && <StatRow stats={metrics[slug].map(([label,value,trend],i)=>({label,value,trend,up:!trend.startsWith('−'),tone:['green','rose','gold','green','green'][i],icon:['shieldPlus','bell','layers','clock','check'][i]}))}/>}
    {!slug?<Overview documents={datasets.integrity.rows}/>:slug==='details'?<Details key={index} row={rows[index]} onUpdate={(column,value)=>update(index,column,value)}/>:<Listing key={slug} slug={slug} rows={rows} update={update} append={append}/>}
  </div>
}

import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { Link, Navigate, useLocation, useSearchParams } from 'react-router-dom'
import Icon from '../../../components/common/Icon.jsx'
import coverageMap from './coverage-map.png'
import { PageHead, Panel, StatRow } from '../parts.jsx'
import { base, datasets, metrics, pages } from './data.js'
import { SecurityActions, InvestigationActions, VerifyFiles } from './SecurityActions.jsx'
import { loadList } from './storage.js'
import './sentinel.css'
import './sentinel-layout.css'

function saved(key, initial) {
  try { return JSON.parse(localStorage.getItem(key)) ?? initial } catch { return initial }
}
function Lines({items}) {
  return <ul className="sx-lines">{items.map(item => <li key={item}>{item}</li>)}</ul>
}
function Person({name,sub}) {
  return <span className="sx-person"><span className="sx-avatar" aria-hidden="true">{name.split(' ').map(word=>word[0]).slice(0,2).join('')}</span><span><strong>{name}</strong>{sub && <small>{sub}</small>}</span></span>
}
function Cell({slug,row,index,value}) {
  if (slug==='activity' && index===0) return <Person name={value}/>
  if (slug==='policies' && index===4) return <span className="sx-compliance"><b>{value}</b><progress aria-label={`${row[0]} compliance`} max="100" value={parseFloat(value) || 0}/></span>
  if (slug==='integrity' && index===0) return <span className="sx-document"><Icon name="fileText" size={24}/><strong>{value}</strong></span>
  if (slug==='integrity' && index===3) return <code className="sx-checksum">{value}</code>
  return value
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
    <Panel className="sx-summary" icon="alert" title={invoice?'Suspicious Document Pattern':row[1]}>
      <p className="sx-lead">{invoice?'Invoice INV-88421 shows unusual structure and potential tampering.':`${row[1]} detected in ${row[3]}.`}</p>
      <dl className="sx-facts">
        { [['Alert ID',row[0]],['Source',row[3]],...(invoice?[['Trade Case','TC-1024']]:[]),['Detected At',row[4]],['Severity',row[2]],['Status',row[5]]].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{['Status','Severity'].includes(label)?<span className="sx-tag" data-status={value}>{value}</span>:value}</dd></div>) }
      </dl>
      <h4 className="sx-section-label"><Icon name="fileText" size={22}/> Description</h4>
      <p>{invoice?'The system detected an unusual pattern in invoice INV-88421, including possible content modification and inconsistent values compared with the related packing list and purchase order.':`${row[1]} requires review by ${row[6]}. Review the affected system and related records before resolving this alert.`}</p>
    </Panel>
    <Panel icon="clock" className="sx-timeline" title="Timeline / Activity" link={{label:'View Full History',to:base+'/activity'}}>
      <ol className="sx-event-list">{[
        ['Alert Created',`Suspicious activity detected in ${row[3]}.`,row[4]],
        ['Auto Analysis Completed','Document integrity and structure checked.',''],
        ['Assigned for Investigation',`Assigned to ${row[6]}.`,''],
        [row[5]==='Resolved'?'Alert Resolved':'Investigation In Progress',row[5]==='Resolved'?'This alert has been marked as resolved.':'Reviewing document sources and metadata.','']
      ].map(([title,text,time])=><li key={title}><i/><div><strong>{title}</strong><small>{text}</small></div>{time && <time>{time}</time>}</li>)}</ol>
    </Panel>
    {invoice && <>
      <Panel className="sx-documents" icon="fileText" title="Affected Documents (3)">
        <ul className="sx-file-list">{[['INV-88421_v3.pdf','Invoice (Current Version)','1.8 MB'],['PackingList_PL-1024.pdf','Packing List (Reference)','1.7 MB'],['PO-7783.pdf','Purchase Order (Reference)','1.2 MB']].map(([name,type,size])=><li key={name}><span className="sx-document"><Icon name="fileText" size={24}/><span><strong>{name}</strong><small>{type}</small></span></span><small>{size}</small><Link to="/dashboard/documents/validation" aria-label={`View ${name}`}><Icon name="eye" size={22}/></Link></li>)}</ul>
      </Panel>
      <Panel className="sx-related-case" icon="briefcase" title="Related Trade Case">
        <dl className="sx-case-facts">{[['Case ID','TC-1024'],['Case Title','Import of Industrial Equipment'],['Counterparty','BlueWave Trading'],['Trade Route','Shanghai, CN → Alexandria, EG'],['Shipment Value','USD 245,000.00'],['Current Stage','Document Review']].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>
        <Link to="/dashboard/workspace/case/TC-1024" className="sx-text-link">Open Trade Case Details <Icon name="arrowRight" size={18}/></Link>
      </Panel>
    </>}
    <Panel className="sx-stakeholders" icon="users" title="Related Stakeholders">
      <ul className="sx-people-list">{[[row[6],'Investigator'],['Amina Hassan','Case Owner'],['Youssef Salem','Reviewer']].filter(([name],index,all)=>all.findIndex(item=>item[0]===name)===index).map(([name,role])=><li key={name}><Person name={name}/><span className="sx-tag">{role}</span></li>)}</ul>
    </Panel>
    <InvestigationActions row={row} onUpdate={onUpdate}/>
    <Panel className="sx-notes" icon="comment" title={`Investigation Notes (${notes.length})`}>
      <ul className="sx-note-list">{notes.map((note,index)=>{const [name,...text]=note.split(' · ');return <li key={index}><Person name={name}/><p>{text.join(' · ') || note}</p></li>})}</ul>
      <form className="sx-note-form" onSubmit={e=>{e.preventDefault();if(!draft.trim())return;const next=[...notes,'Mohamed Ragab · '+draft.trim()];localStorage.setItem(key,JSON.stringify(next));setNotes(next);setDraft('')}}>
        <input aria-label="Investigation note" placeholder="Add an investigation note…" value={draft} onChange={e=>setDraft(e.target.value)}/><button type="submit" aria-label="Add investigation note"><Icon name="send" size={20}/></button>
      </form>
    </Panel>
    <Panel className="sx-response" icon="shieldPlus" title="Recommended Response">
      <ul className="sx-response-list">{[['checkCircle','Request an original copy from the supplier for verification.'],['fileText','Re-run document integrity checks (hash and metadata).'],['alert','Place the trade case on hold until verification is complete.']].map(([icon,text])=><li key={text}><Icon name={icon} size={24}/><span>{text}</span></li>)}</ul>
    </Panel>
  </div>
}
function Builder({policy,onSave}) {
  const key='sx-rule-'+(policy?.[0] || 'integrity')
  const initial={enabled:policy ? policy[2]==='Enforced':true,condition:policy?'Shipment value ≥ USD 100,000':'Document checksum is changed',action:policy?'Require enhanced compliance review':'Create a high-priority alert'}
  const [rule,setRule]=useState(()=>saved(key,initial))
  const [message,setMessage]=useState('')
  const [step,setStep]=useState(0)
  const field=(name,value)=>{setRule({...rule,[name]:value});setMessage('')}
  return <Panel className="sx-builder-panel" icon="workflow" title={policy?'Policy Builder':'Integrity Check Rule'}>
    <p className="sx-builder-help">{policy?'Create and customize security policies using rules and conditions.':'Define rules to detect document tampering or unauthorized changes.'}</p>
    <div className="sx-builder">
      <nav aria-label="Builder sections">{[[policy?'Policy Details':'Rule Details','pen'],['Conditions (If)','layers'],['Actions (Then)','arrowRight']].map(([label,icon],index)=><button type="button" key={label} aria-pressed={step===index} onClick={()=>setStep(index)}><Icon name={icon} size={22}/>{label}</button>)}</nav>
      <div>
        <form className="sx-builder-form" noValidate onSubmit={event=>{
          event.preventDefault()
          if (!rule.condition.trim()) { setStep(1); setMessage('Enter a rule condition.'); return }
          if (!rule.action.trim()) { setStep(2); setMessage('Enter a rule action.'); return }
          localStorage.setItem(key,JSON.stringify(rule));onSave?.(rule.enabled);setMessage('Changes saved')
        }}>
          <div className="sx-builder-top"><h4>{policy?'Editing Policy: '+policy[0]:'Editing Rule: Detect Document Tampering'}</h4><label className="sx-enabled"><input type="checkbox" role="switch" checked={rule.enabled} onChange={event=>field('enabled',event.target.checked)}/>{policy?'Enforcement':'Active'}</label></div>
          <div className="sx-rule-flow">
            <label className="sx-rule-field" hidden={step===2}><span className="sx-rule-badge">If</span><input required aria-label="Rule condition" value={rule.condition} onChange={event=>field('condition',event.target.value)}/></label>
            {step===0 && <Icon className="sx-rule-arrow" name="arrowRight" size={26}/>}
            <label className="sx-rule-field sx-rule-field--then" hidden={step===1}><span className="sx-rule-badge">Then</span><input required aria-label="Rule action" value={rule.action} onChange={event=>field('action',event.target.value)}/></label>
          </div>
          {!policy && <fieldset className="sx-notify"><legend>Notify</legend>{['Case Owner','Compliance Lead'].map(person=><label key={person}><input type="checkbox" checked={(rule.recipients || ['Case Owner','Compliance Lead']).includes(person)} onChange={event=>{const recipients=rule.recipients || ['Case Owner','Compliance Lead'];field('recipients',event.target.checked?[...recipients,person]:recipients.filter(value=>value!==person))}}/>{person}</label>)}</fieldset>}
          <div className="sx-builder-buttons"><button type="button" onClick={()=>{setRule(saved(key,initial));setMessage('Changes discarded')}}>Cancel</button><button type="submit" className="sx-primary"><Icon name="check" size={20}/>Save Changes</button></div>
          {message && <p className="sx-feedback" role="status">{message}</p>}
        </form>
      </div>
    </div>
  </Panel>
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
      <StyledSelect aria-label="Date range" value={period} onChange={e=>setPeriod(e.target.value)}><option>Last 7 Days</option><option>Today</option><option>All Time</option></StyledSelect>
      <StyledSelect aria-label="User" value={user} onChange={e=>setUser(e.target.value)}><option value="">All Users</option>{[...new Set(rows.map(r=>r[0]))].map(v=><option key={v}>{v}</option>)}</StyledSelect>
      <StyledSelect aria-label="Action" value={action} onChange={e=>setAction(e.target.value)}><option value="">All Actions</option>{[...new Set(rows.map(r=>r[1]))].map(v=><option key={v}>{v}</option>)}</StyledSelect>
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
    <StyledSelect aria-label={headers[column]} value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All {headers[column]}</option>{Array.from(new Set(rows.map(r=>r[column]))).map(v=><option key={v}>{v}</option>)}</StyledSelect></div>
    {creating && <form onSubmit={addRecord}><input autoFocus required aria-label="Name" placeholder="Name" value={name} onChange={e=>setName(e.target.value)}/><button>Create</button><button type="button" onClick={()=>setCreating(false)}>Cancel</button></form>}
    <Panel className="sx-tablecard" icon="list" title={title}>
      {slug==='alerts' && <div className="sx-status-tabs" aria-label="Alert status">{['','Open','In Progress','Resolved'].map(status=><button key={status} aria-pressed={filter===status} onClick={()=>setFilter(status)}>{status || 'All Alerts'}</button>)}</div>}<div className="sx-scroll" role="region" aria-label={`${title}, scroll horizontally to view all columns`} tabIndex={0}><table data-kind={slug}><thead><tr>{headers.map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{visible.map(r=><tr key={r.join('|')} className={r===row && ['alerts','policies'].includes(slug)?'selected':''}>{r.map((v,i)=><td key={i}>{i===0 && ['alerts','policies'].includes(slug)?<button onClick={()=>setIndex(rows.indexOf(r))}>{v}</button>:i===column?<span className="sx-tag" data-status={v}>{v}</span>:slug==='alerts' && i===2?<span className="sx-tag" data-status={v}>{v}</span>:<Cell slug={slug} row={r} index={i} value={v}/>}</td>)}</tr>)}</tbody></table>{!visible.length && <p>No matching records.</p>}</div></Panel>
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

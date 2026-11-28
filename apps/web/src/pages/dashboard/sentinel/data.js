export const base = '/dashboard/sentinelx'
export const pages = [
  ['', 'Security Overview', 'Real-time security monitoring, risk detection, and compliance for your trade operations.'],
  ['alerts', 'Security Alerts', 'Monitor, investigate, and manage security alerts across the platform.'],
  ['details', 'Alert Details', 'Review the full context of this security alert, investigate the cause, and take action.'],
  ['integrity', 'Document Integrity', 'Monitor, verify, and ensure the authenticity and integrity of trade documents.'],
  ['activity', 'Activity Log', 'A complete audit trail of SentinelX activities, access events, and security actions.'],
  ['policies', 'Security Policies', 'Define, enforce, and manage security and compliance policies across trade operations.'],
]
export const tabs = pages.map(([slug,label]) => {
  const to = slug ? base + '/' + slug : base
  return { label, title: label, to, end: true, match: path => path === to }
})
export const metrics = {
  '': [['Security Score','99.4%','+0.8%'],['Active Alerts','18','+12%'],['High Risks','5','−28%'],['Security Incidents','0',''],['System Uptime','99.9%','+0.1%']],
  alerts: [['Total Alerts','128','+12%'],['High Severity','18','+50%'],['Medium Severity','34','−15%'],['Low Severity','76','−8%'],['Resolved Today','29','+26%']],
  integrity: [['Verified Documents','1,284','+12%'],['Integrity Issues','27','+35%'],['Under Review','18','−28%'],['Total Scans','1,329','+11%'],['Integrity Rate','97.8%','+0.9%']],
  activity: [['Total Activities','1,248','+12%'],['Security Events','142','+8%'],['User Actions','986','+14%'],['Critical Events','6','+50%']],
  policies: [['Active Policies','24','+20%'],['Paused Policies','3','−40%'],['Total Policies','27','+12%'],['Non-Compliant','2','−50%']],
}
export const datasets = {
  alerts: {
    title:'Security Alerts', headers:['Alert ID','Alert Title','Severity','Affected System','Detected At','Status','Assigned To'],
    rows:[
      ['ALR-88421','Suspicious Document Modification','High','Document Agent','Today, 10:24 AM','Open','Amina Hassan'],
      ['ALR-88417','Unusual Login Activity','Medium','User Access','Today, 09:17 AM','In Progress','Mostafa Khaled'],
      ['ALR-88399','Multiple Failed Login Attempts','High','Authentication','Yesterday, 11:46 PM','Open','Youssef Salem'],
      ['ALR-88376','Unusual Trade Data Flow','Medium','Trade Cases','Yesterday, 04:32 PM','In Progress','Amina Hassan'],
      ['ALR-88355','Potential Data Exfiltration','High','System Integrations','Jan 23, 02:11 PM','Open','Mostafa Khaled'],
    ]},
  integrity: {
    title:'Monitored Documents', headers:['Document Name','Document Number','Type','Checksum (SHA-256)','Last Scan','Integrity Status','Anomaly'],
    rows:[
      ['Commercial Invoice.pdf','INV-88421','Commercial Invoice','9f3d2a7e…b8c1d9a4','Today, 10:24 AM','Verified','None'],
      ['Packing_List.pdf','PL-88421','Packing List','4a6e1b9c…d2f7e9c1','Today, 10:21 AM','Verified','None'],
      ['Credit_Note.pdf','CN-7713','Credit Note','b7c9e3a1…f0d8b6e2','Today, 09:55 AM','Changed','Content Modified'],
      ['Receipt.pdf','RC-55890','Receipt','d1e4c5b8…a9f3d7e0','Yesterday, 04:40 PM','Verified','None'],
      ['Goods_Received_Note.xlsx','GRN-44021','Goods Received Note','e8a7d2c3…b5f6e4a9','Yesterday, 02:11 PM','Tampered','Hash Mismatch'],
    ]},
  activity: {
    title:'Activity Log',headers:['User','Action','Resource / Affected Item','Event Type','Date & Time'],
    rows:[
      ['Mohamed Ragab','Created a new rule','Document Validation Discrepancy','Configuration','Today, 10:24 AM'],
      ['Amina Hassan','Updated rule conditions','Commercial Invoice Approval','Configuration','Today, 09:57 AM'],
      ['Mostafa Khaled','Resolved a security alert','Unusual Trade Flow (TC-1024)','Security','Today, 09:41 AM'],
      ['Youssef Salem','Viewed a flagged document','INV-88421_v3.pdf','Access','Today, 09:18 AM'],
      ['Amina Hassan','Invited a new team member','Sara Ibrahim','User Management','Yesterday, 05:32 PM'],
      ['Mohamed Ragab','Blocked a watchlist entity','Delta Trading Co.','Security','Yesterday, 03:15 PM'],
      ['Mostafa Khaled','Exported compliance report','UCP 600 Compliance Report','Compliance','Yesterday, 01:22 PM'],
      ['Youssef Salem','Logged in to SentinelX','Web Portal','Authentication','Yesterday, 09:05 AM'],
    ]},
  policies: {
    title:'Security Policies',headers:['Policy Name','Type','Enforcement','Scope','Compliance','Last Updated'],
    rows:[
      ['Document Integrity Policy','Data Security','Enforced','All Documents','98%','Today, 10:24 AM'],
      ['Access Control Policy','Access Management','Enforced','All Users & Teams','100%','Today, 09:17 AM'],
      ['Trade Compliance Policy','Regulatory','Paused','International Trade','85%','Yesterday, 04:32 PM'],
      ['Watchlist Screening Policy','Risk & Screening','Enforced','All Counterparties','97%','Today, 08:56 AM'],
      ['Data Retention Policy','Data Governance','Enforced','System & Trade Data','100%','Yesterday, 02:11 PM'],
    ]},
}

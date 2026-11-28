// ------------------------------------------------------------
// Example data for "Document Agent" (taken from the designs).
// Replace with the Backend responses when the API is ready.
// ------------------------------------------------------------

// ---------------- Overview ----------------

export const OVERVIEW_STATS = [
  { icon: 'fileText', label: 'Total Documents', value: '486', trend: '+24%', up: true, tone: 'green' },
  { icon: 'robot', label: 'Processed by AI', value: '462', trend: '(95%)', plain: true, chip: 'neutral', tone: 'green' },
  { icon: 'alert', label: 'Needs Human Review', value: '24', trend: '(5%)', plain: true, chip: 'neutral', tone: 'gold' },
  { icon: 'shieldCheck', label: 'Compliant', value: '438', trend: '(90%)', plain: true, chip: 'neutral', tone: 'green' },
  { icon: 'shieldX', label: 'Non-Compliant', value: '24', trend: '(5%)', plain: true, chip: 'neutral', tone: 'maroon' },
]

export const PROCESSING_STATUS = {
  total: 486,
  label: 'Documents',
  parts: [
    { label: 'Completed', value: 438, text: '438 (90%)', color: '#4d7326' },
    { label: 'In Processing', value: 12, text: '12 (2%)', color: '#f2b225' },
    { label: 'Needs Review', value: 24, text: '24 (5%)', color: '#8a1630' },
    { label: 'Queued', value: 14, text: '14 (3%)', color: '#d9d3cd' },
  ],
}

// done | active | todo
export const PIPELINE = [
  { icon: 'upload', label: 'Upload Documents', state: 'done' },
  { icon: 'cpu', label: 'AI Extraction', state: 'done' },
  { icon: 'scale', label: 'Compliance Checks', state: 'done' },
  { icon: 'user', label: 'Human Review', state: 'active' },
  { icon: 'checkCircle', label: 'Final Result', state: 'todo' },
]

export const DOC_INSIGHTS = [
  { icon: 'check', tone: 'green', title: 'Data Consistency', text: 'Invoice and Packing List are consistent in 18 of 24 recent cases.', value: '75%' },
  { icon: 'alert', tone: 'gold', title: 'Common Issues', text: 'Quantity mismatch is the most frequent issue (58% of discrepancies).', value: '58%' },
  { icon: 'barChart', tone: 'green', title: 'Compliance (L/C)', text: '92% of reviewed documents meet UCP 600 and ISBP 821 requirements.', value: '92%' },
]

export const DOC_ACTIVITY = [
  { kind: 'ok', icon: 'fileText', title: 'Commercial Invoice processed', meta: 'INV-8624 • Supplier: Al Noor Industrial', time: 'Today, 10:24 AM', status: 'Compliant' },
  { kind: 'warn', icon: 'alert', title: 'Discrepancy detected (Invoice vs Packing List)', meta: 'INV-8623 • Case: TC-1024', time: 'Today, 09:17 AM', status: 'Needs Review' },
  { kind: 'ok', icon: 'fileText', title: 'Packing List processed', meta: 'PL-5510 • Case: TC-1024', time: 'Yesterday, 04:32 PM', status: 'Compliant' },
  { kind: 'ok', icon: 'fileText', title: 'L/C document reviewed', meta: 'LC-7781 • Bank: CIB', time: 'Yesterday, 02:11 PM', status: 'Compliant' },
]

// ---------------- Processing ----------------

export const PROCESS_STEPS = [
  { icon: 'upload', title: '1. Upload Documents', text: 'Invoice, Packing List, PO, etc.' },
  { icon: 'brain', title: '2. AI Processing', text: 'Extract and analyze data' },
  { icon: 'scale', title: '3. Validation & Matching', text: 'Check consistency & compliance' },
  { icon: 'userCheck', title: '4. Human Review', text: 'Final verification & approval' },
]

export const GUIDELINES = [
  'Upload trade documents (e.g., Commercial Invoice, Packing List, PO, L/C, etc.).',
  'Files can be single or multiple.',
  'Use clear and readable scans.',
  'All documents must be in English.',
]

export const QUEUE = [
  { id: 1, name: 'TC-1024_Invoice+PL.pdf', meta: '2 files • 3.8 MB', types: ['Invoice', 'Packing List'], at: 'Today, 10:24 AM', status: 'Processing', progress: 87 },
  { id: 2, name: 'TC-1023_PO.pdf', meta: '1 file • 1.2 MB', types: ['Purchase Order'], at: 'Today, 09:17 AM', status: 'Analyzing', progress: 63 },
  { id: 3, name: 'LC_TC-1022.pdf', meta: '1 file • 2.6 MB', types: ['Letter of Credit'], at: 'Yesterday, 04:32 PM', status: 'Pending', progress: 0 },
  { id: 4, name: 'Receipt_TC-1021.pdf', meta: '1 file • 810 KB', types: ['Receipt'], at: 'Yesterday, 02:11 PM', status: 'Completed', progress: 100 },
]

export const BATCH_STEPS = [
  { label: 'Files uploaded', value: '4 / 4' },
  { label: 'Data extraction (OCR & AI)' },
  { label: 'Cross-document validation' },
  { label: 'Compliance checks (UCP 600 / ISBP 821)' },
  { label: 'Preparing results ...' },
]

// ---------------- Validation ----------------

export const CASE = { id: 'TC-1024', shipment: 'SH-78421', documents: 2, processed: 'Today, 10:24 AM' }

export const CASE_DOCS = [
  { title: 'Commercial Invoice', file: 'INV-45873.pdf' },
  { title: 'Packing List', file: 'PL-45873.pdf' },
]

export const SUMMARY = { score: 92, passed: 8, warnings: 2, errors: 1 }

export const COMPARISON = [
  ['Invoice Number', 'INV-45873', 'INV-45873', true],
  ['PO Number', 'PO-98214', 'PO-98214', true],
  ['Total Quantity', '100 Units', '110 Units', false],
  ['Gross Weight', '1,250 kg', '1,250 kg', true],
  ['Net Weight', '1,200 kg', '1,200 kg', true],
  ['Total Value', 'USD 25,000', 'USD 25,000', true],
  ['Incoterms', 'CIF Alexandria', 'CIF Alexandria', true],
]

export const CONFIDENCE = [
  ['Commercial Invoice', 97],
  ['Packing List', 94],
  ['Field Extraction (Avg.)', 95],
]

export const CHECKS = [
  'Invoice ↔ Packing List Consistency',
  'PO ↔ Invoice Verification',
  'L/C Compliance (UCP 600 / ISBP 821)',
  'Document Completeness & Format',
]

// level: error | warning
export const FINDINGS = [
  { level: 'error', title: 'Quantity Mismatch', text: 'Invoice: 100 Units vs Packing List: 110 Units' },
  { level: 'warning', title: 'Missing Field', text: 'UOM not stated in Packing List' },
  { level: 'warning', title: 'Weight Tolerance', text: 'Gross/Net weight within acceptable range (±5%)' },
]

export const EXTRACTED = [
  ['Supplier Name', 'ABC Trading Co.', 'INV / PL', 98],
  ['Buyer Name', 'Delta Import & Export', 'INV / PL', 98],
  ['Invoice Number', 'INV-45873', 'INV', 99],
  ['PO Number', 'PO-98214', 'INV / PL', 98],
  ['Total Value', 'USD 25,000', 'INV', 97],
  ['Incoterms', 'CIF Alexandria', 'INV / PL', 96],
  ['Port of Loading', 'Shanghai, CN', 'INV', 95],
  ['Port of Discharge', 'Alexandria, EG', 'INV / PL', 95],
]

// ---------------- My documents ----------------

export const LIBRARY_STATS = [
  { icon: 'layers', label: 'Total Documents', value: '48', trend: '+20%', up: true, tone: 'green' },
  { icon: 'checkCircle', label: 'Processed', value: '41', trend: '+25%', up: true, tone: 'green' },
  { icon: 'hourglass', label: 'In Processing', value: '4', tone: 'gold' },
  { icon: 'alert', label: 'Needs Review', value: '5', tone: 'gold' },
  { icon: 'xCircle', label: 'Issues Found', value: '2', tone: 'maroon' },
]

export const DOC_TYPES = ['Commercial Invoice', 'Packing List', 'Purchase Order', 'Letter of Credit', 'Credit Note', 'Goods Received Note']
export const DOC_STATUSES = ['Processed', 'In Processing', 'Needs Review', 'Issues Found']

const OWNERS = [
  ['Mohamed Ragab', 'MR'],
  ['Aya Nassar', 'AN'],
  ['Mostafa Mohamed', 'MM'],
]

const BASE_DOCS = [
  ['INV_TC-1024.pdf', '2.4 MB', 'Commercial Invoice', 'INV-1024', 'Nov 20, 2026', '10:24 AM', 'Processed', 0],
  ['PL_TC-1024.pdf', '1.8 MB', 'Packing List', 'PL-1024', 'Nov 20, 2026', '10:26 AM', 'Processed', 1],
  ['PO_TC-1024.pdf', '2.1 MB', 'Purchase Order', 'PO-8876', 'Nov 19, 2026', '04:11 PM', 'In Processing', 2],
  ['LC_TC-1022.pdf', '3.0 MB', 'Letter of Credit', 'LC-4457', 'Nov 18, 2026', '11:32 AM', 'Needs Review', 0],
  ['CRN_TC-1019.pdf', '1.5 MB', 'Credit Note', 'CN-1019', 'Nov 17, 2026', '02:05 PM', 'Processed', 1],
  ['GRN_TC-1018.pdf', '1.9 MB', 'Goods Received Note', 'GRN-1018', 'Nov 16, 2026', '10:40 AM', 'Issues Found', 2],
]

// 48 example documents (the six from the design, then older copies of them)
export const DOCUMENTS = Array.from({ length: 48 }, (_, i) => {
  const base = BASE_DOCS[i % BASE_DOCS.length]
  const round = Math.floor(i / BASE_DOCS.length)
  const caseNo = 1024 - round * 6 - (i % 3)
  const [owner, initials] = OWNERS[base[7]]
  const day = 20 - (i % 6) - round * 2
  return {
    id: i + 1,
    file: round ? base[0].replace(/\d{4}/, String(caseNo)) : base[0],
    size: base[1],
    type: base[2],
    ref: round ? base[3].replace(/\d+$/, (n) => String(Number(n) - round * 7)) : base[3],
    date: round ? `${day > 0 ? 'Nov' : 'Oct'} ${String(day > 0 ? day : 31 + day).padStart(2, '0')}, 2026` : base[4],
    time: base[5],
    status: round ? (i % 9 === 0 ? 'Needs Review' : 'Processed') : base[6],
    owner,
    initials,
  }
})

// ---------------- Review history ----------------

export const HISTORY_STATS = [
  { icon: 'layers', label: 'Total Reviews', value: '128', trend: '+18%', up: true, tone: 'green' },
  { icon: 'checkCircle', label: 'Approved', value: '102', trend: '(79.7%)', plain: true, chip: 'green', tone: 'green' },
  { icon: 'alert', label: 'Needs Revision', value: '20', trend: '(15.6%)', plain: true, chip: 'gold', tone: 'gold' },
  { icon: 'xCircle', label: 'Rejected', value: '6', trend: '(4.7%)', plain: true, chip: 'maroon', tone: 'maroon' },
]

export const REVIEWERS = [
  ['Aya Nassar', 'AN', 'Trade Analyst'],
  ['Mostafa Mohamed', 'MM', 'Operations Specialist'],
  ['Mohamed Aymen', 'MA', 'Trade Manager'],
  ['Mariam Adel', 'MA', 'Compliance Officer'],
  ['Ahmed Hassan', 'AH', 'Senior Reviewer'],
]

export const REVIEWS = [
  { id: 1, file: 'Commercial Invoice.pdf', type: 'Invoice', ref: 'INV-45871', case: 'TC-1024', reviewer: 0, decision: 'Approved', comment: 'All required information is correct and matches the Packing List and Purchase Order.', at: 'Today, 10:24 AM' },
  { id: 2, file: 'Packing List.pdf', type: 'Packing List', ref: 'PL-45871', case: 'TC-1024', reviewer: 1, decision: 'Needs Revision', comment: 'Quantity mismatch (100 vs 110). Please confirm and update the Packing List.', at: 'Today, 09:17 AM' },
  { id: 3, file: 'Purchase Order.pdf', type: 'PO', ref: 'PO-7789', case: 'TC-1023', reviewer: 2, decision: 'Approved', comment: 'Aligned with the commercial invoice and contract terms.', at: 'Yesterday, 04:32 PM' },
  { id: 4, file: 'Credit Note.pdf', type: 'Credit Note', ref: 'CN-2210', case: 'TC-1021', reviewer: 3, decision: 'Rejected', comment: 'Missing reference to original invoice number. Please resubmit with the reference.', at: 'Yesterday, 11:08 AM' },
  { id: 5, file: 'Receipt.pdf', type: 'Receipt', ref: 'RC-3345', case: 'TC-1020', reviewer: 4, decision: 'Approved', comment: 'All details are correct and compliant with company policy.', at: 'Oct 18, 2026, 03:26 PM' },
]

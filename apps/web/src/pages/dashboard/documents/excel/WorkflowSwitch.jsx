import { Link } from 'react-router-dom'

import './excel.css'

// The Local Document Agent offers two workflows on the same local server: PDF comparison (unchanged) and Excel reconciliation.
export default function WorkflowSwitch({ active }) {
  return (
    <nav className="xl-switch" aria-label="Document Agent workflow">
      <Link to="/dashboard/documents/local-agent" className={`xl-switch__tab${active === 'pdf' ? ' is-active' : ''}`} aria-current={active === 'pdf' ? 'page' : undefined}>
        <strong>PDF Document Comparison</strong><span>two PDFs · seven NLP stages · Stage 08 comparison</span>
      </Link>
      <Link to="/dashboard/documents/local-agent/excel" className={`xl-switch__tab${active === 'excel' ? ' is-active' : ''}`} aria-current={active === 'excel' ? 'page' : undefined}>
        <strong>Excel Trade Reconciliation</strong><span>two .xlsx workbooks · rule-based · exact cell evidence</span>
      </Link>
    </nav>
  )
}

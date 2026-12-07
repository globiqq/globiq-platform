import {
  getComparisonDetail, getComparisonSummary, getFinding, getLinkState, getVersionMetadata,
} from '../../../../services/reviewApi.js'
import { hasComparison, hasFinding, hasVersions } from './reviewModel.js'

const IDLE = { state: 'idle', httpStatus: null, data: null }

export const emptyWorkspace = () => ({
  detail: IDLE, summary: IDLE, finding: IDLE, invoice: IDLE, packing: IDLE, link: IDLE,
})

// Reads from the Backend only what the supplied identifiers allow. Nothing is requested for a missing
// or invalid identifier; every read is an independent GET; one failing read never hides the others.
export async function loadWorkspace(s, options = {}) {
  const out = emptyWorkspace()
  const jobs = []
  const run = (key, promise) => jobs.push(promise.then((r) => { out[key] = r }))
  if (hasComparison(s)) {
    run('detail', getComparisonDetail({ runId: s.runId, revision: s.runRevision }, options))
    run('summary', getComparisonSummary({ runId: s.runId, revision: s.runRevision }, options))
  }
  if (hasFinding(s)) run('finding', getFinding({ findingId: s.findingId, revision: s.findingRevision }, options))
  if (hasVersions(s)) {
    run('invoice', getVersionMetadata({ caseId: s.caseId, documentId: s.invoiceDocument, versionId: s.invoiceVersion }, options))
    run('packing', getVersionMetadata({ caseId: s.caseId, documentId: s.packingDocument, versionId: s.packingVersion }, options))
    run('link', getLinkState({
      caseId: s.caseId, invoiceDocument: s.invoiceDocument, invoiceVersion: s.invoiceVersion,
      packingDocument: s.packingDocument, packingVersion: s.packingVersion,
    }, options))
  }
  await Promise.all(jobs)
  return out
}

import { MAX_UPLOAD_BYTES } from '../../../../services/localAgentApi.js'

// Pure logic for the "start a local test run" form (no React, no network).

export const emptySlot = () => ({ kind: 'sample', sampleId: '', file: null })

// A scenario from the catalogue fills both slots and the pair. It never fills the relationship declaration: that stays the tester's explicit act.
export function applyScenario(scenario) {
  if (!scenario) return null
  return { first: { kind: 'sample', sampleId: scenario.first, file: null }, second: { kind: 'sample', sampleId: scenario.second, file: null }, pairId: scenario.pair_id || '' }
}

export function slotError(slot, label) {
  if (slot.kind === 'sample') return slot.sampleId ? null : `Choose a sample for the ${label} document or switch to an upload.`
  if (!slot.file) return `Choose a PDF file for the ${label} document.`
  if (slot.file.size === 0) return `The ${label} file is empty.`
  if (slot.file.size > MAX_UPLOAD_BYTES) return `The ${label} file is larger than 10 MB.`
  return null
}

export function formErrors(form) {
  const errors = [slotError(form.first, 'first'), slotError(form.second, 'second')].filter(Boolean)
  return errors
}

// Builds the request body from the form and the staged upload ids. It carries ids and flags only: never a file path.
export function buildRequest(form, uploaded) {
  const source = (slot, role) => (slot.kind === 'sample' ? { kind: 'sample', id: slot.sampleId } : { kind: 'upload', id: uploaded[role] })
  const declared = form.declare === true
  return {
    sources: { first: source(form.first, 'first'), second: source(form.second, 'second') },
    pair_id: form.pairId || null,
    relationship: declared ? 'declared_synthetic' : 'unresolved',
    synthetic_attestation: declared ? true : null,
    strict_units: form.strictUnits === true,
  }
}

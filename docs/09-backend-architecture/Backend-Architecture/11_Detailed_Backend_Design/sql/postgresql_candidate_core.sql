-- GLOBIQ STAGE11 CONDITIONAL SQL CANDIDATE ONLY, not executed or migration-reviewed.
-- All UUID values assigned by trusted app or qualified adapter; no guessed auth provider.
-- This artifact is illustrative, not a complete commercial-policy/schema implementation.
-- Do not run on real customer data; no RLS assumption and no signed release.
BEGIN;
CREATE TABLE users (
  user_id UUID PRIMARY KEY,
  identity_subject TEXT NOT NULL UNIQUE,
  security_locked BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE organizations (
  organization_id UUID PRIMARY KEY,
  display_name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE memberships (
  membership_id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(user_id),
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  state TEXT NOT NULL CHECK (state IN ('INVITED','ACTIVE','SUSPENDED','REMOVED')),
  operational_role TEXT CHECK (operational_role IN ('VIEWER','CONTRIBUTOR','REVIEWER')),
  revision BIGINT NOT NULL DEFAULT 1 CHECK (revision>0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,membership_id)
);
-- D1.01: at most one ACTIVE org per user; concurrency must use database uniqueness.
CREATE UNIQUE INDEX uq_one_active_org_per_user ON memberships (user_id) WHERE state='ACTIVE';
CREATE INDEX ix_membership_org_state ON memberships (organization_id,state,user_id);
CREATE TABLE admin_grants (
  admin_grant_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  membership_id UUID NOT NULL,
  state TEXT NOT NULL CHECK (state IN ('GRANTED','REVOKED')),
  revision BIGINT NOT NULL DEFAULT 1,
  UNIQUE (organization_id,admin_grant_id),
  FOREIGN KEY (organization_id,membership_id) REFERENCES memberships(organization_id,membership_id)
);
CREATE UNIQUE INDEX uq_current_admin_grant ON admin_grants (membership_id) WHERE state='GRANTED';
-- Last-admin protection is a serialized application/DB transition, not enforced by this index alone.
CREATE TABLE trade_cases (
  trade_case_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  case_state TEXT NOT NULL DEFAULT 'OPEN',
  revision BIGINT NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,trade_case_id)
);
CREATE INDEX ix_case_org_page ON trade_cases(organization_id,created_at,trade_case_id);
CREATE TABLE documents (
  document_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  trade_case_id UUID NOT NULL,
  document_family TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,document_id),
  FOREIGN KEY (organization_id,trade_case_id) REFERENCES trade_cases(organization_id,trade_case_id)
);
CREATE TABLE upload_intents (
  upload_intent_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_id UUID NOT NULL,
  actor_membership_id UUID NOT NULL,
  staged_object_ref TEXT NOT NULL,
  staged_digest TEXT,
  state TEXT NOT NULL CHECK (state IN ('INITIATED','QUARANTINED','READY','COMMITTED','REJECTED','UNKNOWN')),
  revision BIGINT NOT NULL DEFAULT 1,
  UNIQUE (organization_id,upload_intent_id),
  FOREIGN KEY (organization_id,document_id) REFERENCES documents(organization_id,document_id),
  FOREIGN KEY (organization_id,actor_membership_id) REFERENCES memberships(organization_id,membership_id)
);
CREATE TABLE document_versions (
  document_version_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_id UUID NOT NULL,
  upload_intent_id UUID NOT NULL,
  version_number BIGINT NOT NULL CHECK (version_number>0),
  content_digest CHAR(64) NOT NULL,
  private_object_ref TEXT NOT NULL,
  uploader_membership_id UUID NOT NULL,
  provenance_revision BIGINT NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,document_version_id),
  UNIQUE (document_id,version_number),
  UNIQUE (organization_id,upload_intent_id),
  FOREIGN KEY (organization_id,document_id) REFERENCES documents(organization_id,document_id),
  FOREIGN KEY (organization_id,upload_intent_id) REFERENCES upload_intents(organization_id,upload_intent_id),
  FOREIGN KEY (organization_id,uploader_membership_id) REFERENCES memberships(organization_id,membership_id)
);
CREATE INDEX ix_versions_doc_time ON document_versions(organization_id,document_id,created_at DESC);
-- Source bytes/ref/digest immutable after commit; enforce via protected DB role + reviewed trigger.
CREATE TABLE evidence_artifacts (
  evidence_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_version_id UUID NOT NULL,
  evidence_kind TEXT NOT NULL,
  private_object_ref TEXT,
  rights_ref UUID,
  locator JSONB,
  evidence_state TEXT NOT NULL CHECK (evidence_state IN ('CAPTURED','RESTRICTED','SUPERSEDED','UNAVAILABLE')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,evidence_id),
  FOREIGN KEY (organization_id,document_version_id) REFERENCES document_versions(organization_id,document_version_id)
);
CREATE TABLE source_rights_decisions (
  rights_decision_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  source_ref TEXT NOT NULL,
  operation TEXT NOT NULL,
  purpose TEXT NOT NULL,
  processor_ref TEXT,
  recipient_ref TEXT,
  decision_state TEXT NOT NULL CHECK (decision_state IN ('QUALIFIED_ALLOW','DENY','UNKNOWN','REVOKED','EXPIRED')),
  policy_revision TEXT NOT NULL,
  evidence_ref TEXT,
  valid_from TIMESTAMPTZ,
  valid_until TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,rights_decision_id)
);
CREATE TABLE maker_contributions (
  contribution_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_version_id UUID NOT NULL,
  known_user_id UUID REFERENCES users(user_id),
  contributor_kind TEXT NOT NULL,
  qualified_state TEXT NOT NULL CHECK (qualified_state IN ('CLAIMED','QUALIFIED','CONFLICTED','UNKNOWN')),
  supporting_evidence_id UUID,
  effective_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organization_id,document_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,supporting_evidence_id) REFERENCES evidence_artifacts(organization_id,evidence_id)
);
CREATE TABLE provenance_amendments (
  amendment_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_version_id UUID NOT NULL,
  reporter_membership_id UUID NOT NULL,
  claimed_change JSONB NOT NULL,
  evidence_refs JSONB NOT NULL DEFAULT '[]'::jsonb,
  state TEXT NOT NULL CHECK (state IN ('SUBMITTED','UNDER_ASSESSMENT','ASSESSED','RESTRICTED')),
  revision BIGINT NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,amendment_id),
  FOREIGN KEY (organization_id,document_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,reporter_membership_id) REFERENCES memberships(organization_id,membership_id)
);
CREATE TABLE extraction_attempts (
  attempt_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_version_id UUID NOT NULL,
  source_digest CHAR(64) NOT NULL,
  pipeline_revision TEXT NOT NULL,
  rights_decision_id UUID,
  attempt_state TEXT NOT NULL CHECK (attempt_state IN ('PENDING','RUNNING','COMPLETED','FAILED','UNKNOWN','CANCELLED')),
  lease_revision BIGINT NOT NULL DEFAULT 0,
  lease_until TIMESTAMPTZ,
  error_class TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,attempt_id),
  FOREIGN KEY (organization_id,document_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,rights_decision_id) REFERENCES source_rights_decisions(organization_id,rights_decision_id)
);
CREATE TABLE field_candidates (
  candidate_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  attempt_id UUID NOT NULL,
  document_version_id UUID NOT NULL,
  field_key TEXT NOT NULL,
  value_state TEXT NOT NULL CHECK (value_state IN ('PRESENT','MISSING','AMBIGUOUS','UNAVAILABLE')),
  proposed_value JSONB,
  evidence_locator JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,candidate_id),
  FOREIGN KEY (organization_id,attempt_id) REFERENCES extraction_attempts(organization_id,attempt_id),
  FOREIGN KEY (organization_id,document_version_id) REFERENCES document_versions(organization_id,document_version_id)
);
CREATE TABLE review_events (
  review_event_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  document_version_id UUID NOT NULL,
  reviewer_membership_id UUID NOT NULL,
  reviewed_scope JSONB NOT NULL,
  resolved_fields JSONB NOT NULL,
  provenance_revision BIGINT NOT NULL,
  policy_revision TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,review_event_id),
  FOREIGN KEY (organization_id,document_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,reviewer_membership_id) REFERENCES memberships(organization_id,membership_id)
);
CREATE INDEX ix_review_by_version ON review_events(organization_id,document_version_id,created_at DESC);
CREATE TABLE version_scope_links (
  link_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  trade_case_id UUID NOT NULL,
  invoice_version_id UUID NOT NULL,
  packing_version_id UUID NOT NULL,
  confirmer_membership_id UUID NOT NULL,
  scope_mapping JSONB NOT NULL,
  supporting_review_refs JSONB NOT NULL,
  provenance_snapshot JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,link_id),
  FOREIGN KEY (organization_id,trade_case_id) REFERENCES trade_cases(organization_id,trade_case_id),
  FOREIGN KEY (organization_id,invoice_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,packing_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,confirmer_membership_id) REFERENCES memberships(organization_id,membership_id),
  CHECK (invoice_version_id<>packing_version_id)
);
CREATE TABLE comparison_rule_versions (
  rule_version_id UUID PRIMARY KEY,
  rule_key TEXT NOT NULL,
  version_ref TEXT NOT NULL,
  qualification_state TEXT NOT NULL CHECK (qualification_state IN ('DRAFT','QUALIFIED','RETIRED')),
  rule_config JSONB NOT NULL,
  approved_by_ref TEXT,
  UNIQUE(rule_key,version_ref)
);
-- Qualification is policy gated G10-03: a value 'QUALIFIED' cannot create its own authority.
CREATE TABLE comparison_intents (
  comparison_intent_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  trade_case_id UUID NOT NULL,
  requester_membership_id UUID NOT NULL,
  link_id UUID NOT NULL,
  rule_version_id UUID NOT NULL REFERENCES comparison_rule_versions(rule_version_id),
  intent_kind TEXT NOT NULL CHECK (intent_kind IN ('COMPARE','EXPLICIT_RECHECK')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,comparison_intent_id),
  FOREIGN KEY (organization_id,trade_case_id) REFERENCES trade_cases(organization_id,trade_case_id),
  FOREIGN KEY (organization_id,requester_membership_id) REFERENCES memberships(organization_id,membership_id),
  FOREIGN KEY (organization_id,link_id) REFERENCES version_scope_links(organization_id,link_id)
);
CREATE TABLE comparison_runs (
  comparison_run_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  comparison_intent_id UUID NOT NULL,
  invoice_version_id UUID NOT NULL,
  packing_version_id UUID NOT NULL,
  rule_version_id UUID NOT NULL REFERENCES comparison_rule_versions(rule_version_id),
  historical_outcome TEXT NOT NULL CHECK(historical_outcome IN ('NOT_RUN','INCONCLUSIVE','MATCHED','POTENTIAL_DISCREPANCY')),
  result_evidence JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,comparison_run_id),
  FOREIGN KEY (organization_id,comparison_intent_id) REFERENCES comparison_intents(organization_id,comparison_intent_id),
  FOREIGN KEY (organization_id,invoice_version_id) REFERENCES document_versions(organization_id,document_version_id),
  FOREIGN KEY (organization_id,packing_version_id) REFERENCES document_versions(organization_id,document_version_id)
);
CREATE TABLE findings (
  finding_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  comparison_run_id UUID NOT NULL,
  scope_ref JSONB NOT NULL,
  finding_type TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (organization_id,finding_id),
  FOREIGN KEY (organization_id,comparison_run_id) REFERENCES comparison_runs(organization_id,comparison_run_id)
);
CREATE TABLE finding_disposition_events (
  disposition_event_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  finding_id UUID NOT NULL,
  human_actor_membership_id UUID NOT NULL,
  disposition TEXT NOT NULL,
  reason_ref TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organization_id,finding_id) REFERENCES findings(organization_id,finding_id),
  FOREIGN KEY (organization_id,human_actor_membership_id) REFERENCES memberships(organization_id,membership_id)
);
-- Do not activate disposition writes until G10-04 approved.
CREATE TABLE qualification_holds (
  hold_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  source_amendment_id UUID,
  activation_kind TEXT NOT NULL,
  state TEXT NOT NULL CHECK(state IN ('ACTIVE','RESOLVED')),
  revision BIGINT NOT NULL DEFAULT 1,
  activated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  resolved_at TIMESTAMPTZ,
  UNIQUE(organization_id,hold_id),
  FOREIGN KEY (organization_id,source_amendment_id) REFERENCES provenance_amendments(organization_id,amendment_id)
);
CREATE TABLE hold_targets (
  target_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL,
  hold_id UUID NOT NULL,
  target_kind TEXT NOT NULL,
  target_resource_ref UUID NOT NULL,
  target_scope JSONB,
  UNIQUE (hold_id,target_kind,target_resource_ref),
  FOREIGN KEY (organization_id,hold_id) REFERENCES qualification_holds(organization_id,hold_id)
);
-- target_resource_ref is polymorphic; app must resolve authorized, same-org decision lineage.
CREATE INDEX ix_hold_target_current ON hold_targets(organization_id,target_kind,target_resource_ref);
CREATE TABLE idempotency_records (
  idem_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  actor_user_id UUID NOT NULL REFERENCES users(user_id),
  action_key TEXT NOT NULL,
  target_ref TEXT NOT NULL,
  idempotency_key TEXT NOT NULL,
  request_digest CHAR(64) NOT NULL,
  outcome_state TEXT NOT NULL CHECK(outcome_state IN ('PENDING','COMMITTED','UNKNOWN','REJECTED')),
  result_ref TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(organization_id,actor_user_id,action_key,target_ref,idempotency_key)
);
CREATE TABLE decision_audit_records (
  audit_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  actor_user_id UUID,
  actor_membership_id UUID,
  action_key TEXT NOT NULL,
  resource_kind TEXT NOT NULL,
  resource_ref UUID NOT NULL,
  policy_revision TEXT NOT NULL,
  decision_outcome TEXT NOT NULL,
  safe_reason_ref TEXT,
  correlation_ref TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE outbox_messages (
  message_id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(organization_id),
  message_kind TEXT NOT NULL,
  owner_ref UUID NOT NULL,
  payload_ref TEXT NOT NULL,
  delivery_state TEXT NOT NULL CHECK(delivery_state IN ('PENDING','LEASED','ACKED','RETRY','EXHAUSTED','UNKNOWN')),
  lease_revision BIGINT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE catalog_releases (
  release_id UUID PRIMARY KEY,
  release_fingerprint TEXT NOT NULL UNIQUE,
  source_rights_ref TEXT NOT NULL,
  synthetic_label TEXT NOT NULL CHECK(synthetic_label='DEMO'),
  release_state TEXT NOT NULL CHECK(release_state IN ('DRAFT','QUALIFIED','PUBLISHED','WITHDRAWN')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE fictional_supplier_cards (
  supplier_card_id UUID PRIMARY KEY,
  release_id UUID NOT NULL REFERENCES catalog_releases(release_id),
  display_name TEXT NOT NULL,
  is_fictional BOOLEAN NOT NULL CHECK(is_fictional=TRUE),
  verified_supplier BOOLEAN NOT NULL DEFAULT FALSE CHECK(verified_supplier=FALSE),
  synthetic_metadata JSONB NOT NULL,
  UNIQUE(release_id,supplier_card_id)
);
CREATE TABLE fictional_product_cards (
  product_card_id UUID PRIMARY KEY,
  release_id UUID NOT NULL REFERENCES catalog_releases(release_id),
  supplier_card_id UUID NOT NULL,
  display_name TEXT NOT NULL,
  product_origin_state TEXT NOT NULL,
  product_origin TEXT,
  synthetic_metadata JSONB NOT NULL,
  FOREIGN KEY (release_id,supplier_card_id) REFERENCES fictional_supplier_cards(release_id,supplier_card_id),
  CHECK ((product_origin_state='UNKNOWN' AND product_origin IS NULL) OR product_origin_state<>'UNKNOWN')
);
-- Source rights for published catalog, link->exact source type, immutable event enforcement,
-- stable-person matching and policy qualifications require additional reviewed application/domain controls.
COMMIT;

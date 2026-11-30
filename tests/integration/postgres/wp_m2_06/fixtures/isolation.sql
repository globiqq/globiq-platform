-- Fictional resources. All tables belong to the disposable proof schema.
CREATE TABLE proof.m206_parent (
    tenant text NOT NULL,
    resource_id integer NOT NULL,
    PRIMARY KEY (tenant, resource_id)
);
CREATE TABLE proof.m206_child (
    id integer PRIMARY KEY,
    tenant text NOT NULL,
    parent_id integer NOT NULL,
    CONSTRAINT m206_child_tenant_parent_fk FOREIGN KEY (tenant, parent_id)
        REFERENCES proof.m206_parent (tenant, resource_id)
);
INSERT INTO proof.m206_parent VALUES ('tenant_a', 10), ('tenant_b', 20);
INSERT INTO proof.m206_child VALUES (1, 'tenant_a', 10), (2, 'tenant_b', 20);

CREATE TABLE proof.m206_rows (
    tenant text NOT NULL,
    id integer NOT NULL,
    label text NOT NULL,
    PRIMARY KEY (tenant, id)
);
CREATE TABLE proof.m206_labels (
    tenant text NOT NULL,
    id integer NOT NULL,
    label text NOT NULL,
    PRIMARY KEY (tenant, id)
);
INSERT INTO proof.m206_rows VALUES ('tenant_a', 1, 'fictional-a'), ('tenant_b', 1, 'fictional-b');
INSERT INTO proof.m206_labels VALUES ('tenant_a', 1, 'label-a'), ('tenant_b', 1, 'label-b');

-- This setting is deliberately writable by the runner. These policies test
-- PostgreSQL mechanics and make no assertion about tenant authentication.
CREATE POLICY m206_rows_context ON proof.m206_rows
    USING (tenant = NULLIF(current_setting('globiq.fixture_tenant', true), ''))
    WITH CHECK (tenant = NULLIF(current_setting('globiq.fixture_tenant', true), ''));
CREATE POLICY m206_labels_context ON proof.m206_labels
    USING (tenant = NULLIF(current_setting('globiq.fixture_tenant', true), ''));
ALTER TABLE proof.m206_rows ENABLE ROW LEVEL SECURITY;
ALTER TABLE proof.m206_rows FORCE ROW LEVEL SECURITY;
ALTER TABLE proof.m206_labels ENABLE ROW LEVEL SECURITY;
ALTER TABLE proof.m206_labels FORCE ROW LEVEL SECURITY;

-- Reuse the resource-owner adapters already tested by WP-M2-04 and WP-M2-05.
CREATE TABLE proof.wp_m2_04_resource (
    id uuid PRIMARY KEY, org uuid NOT NULL, case_id uuid NOT NULL,
    source_id uuid NOT NULL, source_org uuid NOT NULL, source_case uuid NOT NULL,
    revision integer NOT NULL, rights_revision integer NOT NULL, policy_revision integer NOT NULL,
    eligible boolean NOT NULL, rights jsonb NOT NULL, fields jsonb NOT NULL
);
CREATE TABLE proof.wp_m2_04_effect (resource_id uuid NOT NULL);
CREATE TABLE proof.wp_m2_04_audit (resource_id uuid NOT NULL);

CREATE TABLE proof.wp_m2_05_resource (
    id uuid PRIMARY KEY, organization_id uuid NOT NULL, revision bigint NOT NULL,
    policy_revision bigint NOT NULL, value bigint NOT NULL, private_content text NOT NULL,
    allowed_effect boolean NOT NULL, allowed_disclosure boolean NOT NULL
);
CREATE TABLE proof.wp_m2_05_effect (
    id uuid PRIMARY KEY, resource_id uuid NOT NULL REFERENCES proof.wp_m2_05_resource,
    revision bigint NOT NULL
);

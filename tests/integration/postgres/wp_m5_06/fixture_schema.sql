REVOKE ALL ON SCHEMA wp_m5_06 FROM PUBLIC;
GRANT USAGE ON SCHEMA wp_m5_06 TO globiq_m2_runner;
SET LOCAL search_path = wp_m5_06, pg_catalog;

CREATE TABLE scope (
    id uuid PRIMARY KEY,
    organization uuid NOT NULL,
    revision bigint NOT NULL DEFAULT 1 CHECK (revision > 0),
    target uuid,
    digest text
);
CREATE TABLE snapshot (
    scope_id uuid NOT NULL REFERENCES scope,
    id uuid NOT NULL,
    digest text NOT NULL CHECK (digest ~ '^[0-9a-f]{64}$'),
    body bytea NOT NULL,
    PRIMARY KEY (scope_id, id, digest)
);
ALTER TABLE scope ADD FOREIGN KEY (id, target, digest)
    REFERENCES snapshot (scope_id, id, digest);
ALTER TABLE scope ADD CHECK ((target IS NULL) = (digest IS NULL));
CREATE TABLE candidate (
    scope_id uuid NOT NULL,
    target uuid NOT NULL,
    digest text NOT NULL,
    revision bigint NOT NULL CHECK (revision > 0),
    PRIMARY KEY (scope_id, target),
    FOREIGN KEY (scope_id, target, digest) REFERENCES snapshot
);
CREATE TABLE authority (
    scope_id uuid NOT NULL REFERENCES scope,
    actor bigint NOT NULL,
    membership uuid NOT NULL,
    organization uuid NOT NULL,
    operation text NOT NULL,
    purpose text NOT NULL,
    revision bigint NOT NULL CHECK (revision > 0),
    effective timestamptz NOT NULL,
    expires timestamptz NOT NULL CHECK (expires > effective),
    revoked boolean NOT NULL DEFAULT false,
    PRIMARY KEY (scope_id, actor, operation)
);
CREATE TABLE transition (
    id uuid PRIMARY KEY,
    scope_id uuid NOT NULL REFERENCES scope,
    before_revision bigint NOT NULL,
    before_target uuid,
    before_digest text,
    after_revision bigint NOT NULL CHECK (after_revision = before_revision + 1),
    after_target uuid NOT NULL,
    after_digest text NOT NULL,
    UNIQUE (scope_id, after_revision),
    CHECK ((before_target IS NULL) = (before_digest IS NULL)),
    FOREIGN KEY (scope_id, before_target, before_digest) REFERENCES snapshot,
    FOREIGN KEY (scope_id, after_target, after_digest) REFERENCES snapshot
);

GRANT SELECT ON ALL TABLES IN SCHEMA wp_m5_06 TO globiq_m2_runner;
GRANT UPDATE (revision, target, digest) ON scope TO globiq_m2_runner;
GRANT INSERT ON transition TO globiq_m2_runner;

CREATE FUNCTION lock_scope_on_qualification_change() RETURNS trigger
LANGUAGE plpgsql SET search_path = wp_m5_06, pg_catalog AS $$
BEGIN
    IF TG_OP = 'UPDATE' AND OLD.scope_id <> NEW.scope_id THEN
        RAISE EXCEPTION 'Fixture qualification cannot change scope';
    END IF;
    IF TG_OP = 'DELETE' THEN
        PERFORM 1 FROM scope WHERE id = OLD.scope_id FOR UPDATE;
        RETURN OLD;
    END IF;
    PERFORM 1 FROM scope WHERE id = NEW.scope_id FOR UPDATE;
    RETURN NEW;
END;
$$;
CREATE TRIGGER authority_scope_lock
BEFORE INSERT OR UPDATE OR DELETE ON authority
FOR EACH ROW EXECUTE FUNCTION lock_scope_on_qualification_change();
CREATE TRIGGER candidate_scope_lock
BEFORE INSERT OR UPDATE OR DELETE ON candidate
FOR EACH ROW EXECUTE FUNCTION lock_scope_on_qualification_change();

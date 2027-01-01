-- Roles and database of one shared synthetic environment. Run it with psql as a database administrator:
--   psql -X -h <host> -U <administrator> -d postgres -v environment=development -f infra/synthetic/prepare_database.sql
-- environment is development or staging. A second run changes nothing that exists. It sets no password: do that
-- next with \password globiq_<environment>_owner and \password globiq_<environment>_app.
\set ON_ERROR_STOP on
\if :{?environment}
\else
    \set environment missing
\endif
SELECT 1 / (:'environment' IN ('development', 'staging'))::int AS environment_is_known;
SELECT 1 / (current_setting('server_version_num')::int / 10000 = 17)::int AS postgresql_is_17;
\set database globiq_ :environment
\set owner :database _owner
\set app :database _app

-- Refuse an unrelated database or a privileged pre-existing role before changing any ACL or password.
SELECT 1 / (NOT EXISTS (
    SELECT 1 FROM pg_database
    WHERE datname = :'database' AND pg_get_userbyid(datdba) <> :'owner'
))::int AS database_has_expected_owner;
SELECT 1 / (NOT EXISTS (
    SELECT 1 FROM pg_roles r WHERE rolname IN (:'owner', :'app') AND (
        NOT rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls
        OR EXISTS (SELECT 1 FROM pg_auth_members WHERE member = r.oid)
    )
))::int AS existing_roles_are_restricted;

SELECT format('CREATE ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT', name)
FROM (VALUES (:'owner'), (:'app')) AS wanted (name)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = name) \gexec
SELECT format('CREATE DATABASE %I OWNER %I TEMPLATE template0 ENCODING ''UTF8''', :'database', :'owner')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'database') \gexec

-- No role of another environment on this server can connect.
REVOKE ALL ON DATABASE :"database" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"database" TO :"app";
-- A tenant proof is good for 60 seconds. No transaction of the application may outlive it.
ALTER ROLE :"app" IN DATABASE :"database" SET transaction_timeout = '55s';

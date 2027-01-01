# VS-001: DevOps handoff for the synthetic Development and Staging environments

How to configure, start, prepare, check and reset the VS-001 application in two separate environments with fictional data. **Nothing is deployed, and this is not a production guide.** No real data, account or document may enter these environments. The API itself is described in [SESSION_API.md](../../apps/api/SESSION_API.md).

## 1. What runs

One HTTPS origin for each environment, for example `https://dev.example.test`:

```text
browser -> web server (HTTPS) -> built files of apps/web
                              -> five /auth/ routes -> one API process -> PostgreSQL 17
```

| Part | Needs |
| --- | --- |
| API | CPython 3.12 on Linux x86_64, as in CI, and `apps/api/requirements.lock`. The lock holds no wheels for other Linux builds |
| Web app | Node 22 (`apps/web/.nvmrc`) to build. Static files afterwards |
| Database | PostgreSQL 17, one server for each environment if possible. No Redis, queue, object storage or worker |

## 2. Configuration

Give these to the API process from a secret store. Never commit a filled copy. `globiq.config.shared_synthetic` refuses to start on a missing or unsafe value, and names the variable only.

```sh
GLOBIQ_ENV=                # development-synthetic or staging-synthetic
GLOBIQ_SECRET_KEY=         # random, 50 characters or more, different in each environment
GLOBIQ_TENANT_PROOF_KEY=   # random, 32 bytes or more, different from every other key
GLOBIQ_ALLOWED_HOSTS=      # the public host name, without a port, for example dev.example.test
GLOBIQ_TRUSTED_PROXIES=    # networks of our own web servers only, for example 10.0.4.0/28
GLOBIQ_DB_HOST=
GLOBIQ_DB_PORT=
GLOBIQ_DB_USER=            # globiq_development_app or globiq_staging_app for the application
GLOBIQ_DB_PASSWORD=
GLOBIQ_DB_SSLROOTCERT=     # the CA file of the database. Required for a remote database. Loopback IPs and localhost use plain TCP
```

* Create a key with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
* The database name follows from `GLOBIQ_ENV`: `globiq_development` or `globiq_staging`. It cannot be set, so one environment cannot use the other's database by mistake.
* Over a network the database connection must use TLS with a verified name. The rehearsal used `127.0.0.1` without TLS, so test this connection first.
* Do not set `PGHOSTADDR`, `PGSERVICE`, `PGSERVICEFILE`, `PGOPTIONS`, or any `GLOBIQ_*_AUTHORITY_KEY`. The process refuses them.
* A new `GLOBIQ_SECRET_KEY` ends every session. A new `GLOBIQ_TENANT_PROOF_KEY` needs step 3 of section 4 again, and every private read answers 503 until then.

## 3. Build and start

```sh
# API. Run from the repository root. Use the same activated environment for sections 4, 7 and 8.
python3.12 -m venv /opt/globiq/venv
. /opt/globiq/venv/bin/activate
/opt/globiq/venv/bin/pip install --require-hashes --no-deps --only-binary :all: -r apps/api/requirements.lock

# Web app. Set no VITE_ variable: everything is on the same origin.
(cd apps/web && npm ci && npm test && npm run build)      # the result is apps/web/dist

# Start, from the repository root, with the variables of section 2
PYTHONPATH=apps/api/src /opt/globiq/venv/bin/waitress-serve --listen=127.0.0.1:8000 --threads=8 \
  --no-clear-untrusted-proxy-headers globiq.config.wsgi:application
```

The entry point is `globiq.config.wsgi:application`, with `PYTHONPATH=apps/api/src`. It always loads the shared settings. It stops when the database login is not the restricted application role, or when the database is not reachable, so let the service manager start it again.

The server is Waitress 3.0.2, chosen by the owner for these synthetic environments. This command was run on Windows, not yet on a Linux host. Django's `runserver` must not be used here.

* **Never publish Waitress.** It speaks plain HTTP. Listen on `127.0.0.1`, or on a private address that only our own web server can reach. Not on `0.0.0.0`, and not on a Unix socket: that reports no peer address.
* Keep `--no-clear-untrusted-proxy-headers`, and set **no** `--trusted-proxy`. The application compares the real peer address with `GLOBIQ_TRUSTED_PROXIES` and ignores forwarded headers from everybody else. By default Waitress removes these headers, and every request would be redirected to HTTPS again. With `--trusted-proxy` it could replace the peer address that this check needs.
* For a same-host proxy set `GLOBIQ_TRUSTED_PROXIES=127.0.0.1/32` and isolate the host from untrusted local processes. Loopback identifies the host, not the individual proxy process.
* At most 8 threads for each process, the size of its connection pool. All processes together must stay below `max_connections`.

## 4. Prepare the database

Three logins, never shared: a PostgreSQL administrator for steps 1 and 3, the owner for steps 2, 4 and 5, and the application. For steps 2 to 5 set the variables of section 2, with `GLOBIQ_DB_USER` and `GLOBIQ_DB_PASSWORD` of the named login. Shown for Development, from the repository root:

```sh
# 1. Administrator. Verify server, port, database owner and environment first.
# Use the same port and TLS settings for every psql call. For a remote host set
# PGSSLMODE=verify-full, PGSSLROOTCERT and PGPORT explicitly in the psql shell.
# Stop on any error. Set passwords only for newly created logins.
psql -X -h <host> -U <administrator> -d postgres -v environment=development -f infra/synthetic/prepare_database.sql
psql -X -h <host> -U <administrator> -d postgres -c '\password globiq_development_owner'
psql -X -h <host> -U <administrator> -d postgres -c '\password globiq_development_app'

# 2. globiq_development_owner. All migrations, 0001 to 0020.
python apps/api/manage.py migrate --no-input --settings=globiq.config.shared_synthetic

# 3. Administrator. Tenant isolation, with the same GLOBIQ_TENANT_PROOF_KEY as the application.
python apps/api/manage.py provision_tenant_isolation --settings=globiq.config.shared_synthetic

# 4. globiq_development_owner. Exactly the tested rights for the application role.
python scripts/dev/shared_environment.py grant

# 5. globiq_development_owner. Fictional people and companies.
python scripts/dev/shared_environment.py seed --state /private/globiq-development
```

* **Step 3 needs a real superuser.** It creates a role and controls the server log while it stores the key. Many managed PostgreSQL services give none. Confirm this before you choose one.
* Preparation refuses a conflicting database owner or a privileged login. Investigate any existing roles, database ACLs and explicit column grants before reuse. Do not rotate existing passwords during a repeat run.
* Start the first seed only with a migrated database containing no users and a dedicated private directory. The directory may contain only `accounts.json` on a repeat run. Never point it at a shared parent folder. An incomplete seed requires investigation before recreating that environment. A repeat run checks the expected accounts and a password hash before proceeding.
* For a new version: stop the application, back up, run steps 2 and 4, start, and check readiness.
* A transaction of the application ends after 55 seconds. Its tenant proof is good for 60. Keep this limit.
* Never reverse a migration on a filled database. The guards refuse it. Restore a backup instead.

## 5. Web server: HTTPS, routing and headers

An nginx example. It was **not run here**. The rehearsal used a small test proxy with the same rules.

```nginx
location ~ ^/auth/(csrf|login|session|logout|context)/$ {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $http_host;                  # the CSRF check compares it with Origin
    proxy_set_header X-Forwarded-For $remote_addr;     # replace, never append
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Forwarded-Host "";
    proxy_set_header Forwarded "";
    proxy_cache off;
}
location / {
    root /srv/globiq/web;                              # apps/web/dist
    try_files $uri /index.html;
    add_header Content-Security-Policy "frame-ancestors 'none'" always;
    add_header X-Content-Type-Options nosniff always;
}
```

* Send only these five routes to the API. Other `/auth/` paths are pictures of the web app. Do not publish `/membership/`, `/api/v1/` or `/health/`.
* The web app and the API must share one HTTPS origin. The cookies are `__Host-` and `Secure`, so plain HTTP and a second domain do not work. Redirect port 80 to HTTPS.
* `Cache-Control: no-store`, `Vary: Cookie`, `Set-Cookie` and `X-Globiq-Session-Binding` must reach the browser unchanged. Without them the web app closes the workspace. Put no cache or CDN in front of these routes.
* `GLOBIQ_TRUSTED_PROXIES` must hold the address that the API sees. With another load balancer in front, `X-Forwarded-For` must still name the real client. Otherwise everybody shares one sign-in limit: 50 failures in 15 minutes.
* Do not log cookies, request bodies, `X-CSRFToken` or the session binding headers.

## 6. Synthetic people and reset

`seed` writes `accounts.json` into the private folder, with one random password for everybody and what each person must see. It prints no password. Keep the folder outside the repository and give it to testers through the secret store.

* The people are those of [SESSION_API.md](../../apps/api/SESSION_API.md#run-it-locally), with one difference: `dina` is an ordinary `VIEWER`. Her 403 comes from a rule of the local developer server only, and no approved rule restricts a member.
* `ahmed` has an Admin Grant and no role. No product command can produce that, so the seed writes this one fixture row.
* Company creation is on in the seed process only. In the application it is off.

**Reset one environment.** History and evidence cannot be deleted by design, so a reset recreates the database. It ends every session and removes everything in that one environment.

1. Confirm the target server, port, database name and owner against the environment inventory. Take and verify a backup, including the two keys and a matching private account file. Stop only that application. An idle process may have no connections, so PostgreSQL alone cannot establish that the service is stopped.
2. As the administrator: `psql -X -h <host> -U <administrator> -d postgres -c 'DROP DATABASE globiq_development'`. PostgreSQL refuses while the application is connected. Never add `FORCE`. Check the name first: it cannot be undone.
3. Move the old `accounts.json` away. The seed refuses a file whose credentials do not match. A cloned database with identical credentials cannot be distinguished this way. Then repeat section 4. The two logins and their passwords stay, so skip `\password`.

## 7. Checks

| Check | Request | Meaning |
| --- | --- | --- |
| Alive | `curl -H 'Host: dev.example.test' http://127.0.0.1:8000/health/live` | 200: the process answers. It does not touch the database |
| Ready | the same with `/health/ready` | 200: PostgreSQL 17, restricted login, auth-route grants and a tenant proof checked. The probe does not verify seed contents or exercise a sign-in. Otherwise 503, and the reason is in the log only |

Probes go directly to the process with an allowed `Host`, inside the private network. Restart only on repeated liveness failure. Remove an unready process from traffic and investigate its dependencies. A database outage alone is not a restart signal.

After each deployment, run the smoke test through the public address:

```sh
python scripts/dev/shared_smoke.py --origin https://dev.example.test --accounts /private/globiq-development/accounts.json
```

It checks the page and, for each of the ten people who can sign in, sign-in, session, context, session and sign-out. It adds sessions and their events, checks refusal of a foreign Origin and then signs in with valid credentials. Use `--ca-file` for a private certificate. It does not run the page's scripts, so open the site in a browser as well.

To rehearse everything here with Waitress on a private, temporary PostgreSQL 17, in two parts that can run at the same time. Use a Python environment made from `requirements.lock`. The rehearsal also needs PostgreSQL 17 client and server tools, OpenSSL and curl on PATH. The temporary files go to `TMPDIR` (`TMP` on Windows):

```sh
python tests/integration/vs001_session/shared_rehearsal.py --site apps/web/dist --part environment   # steps, seed, reset
python tests/integration/vs001_session/shared_rehearsal.py --site apps/web/dist --part server        # Waitress, headers, routes
```

## 8. Operations and remaining owners

| Owner | Responsibility |
| --- | --- |
| Founder | Founder verification, risk acceptances and the merge |
| DevOps | Hosts, DNS, certificates, HSTS, secret store, network rules, service manager, log collection. The application logs warnings and errors to stderr |
| DevOps | Backup and a tested restore, together with both keys. Alerts on 503, on "Not ready", and on the three messages listed in the [evidence record](../../evidence/product-runtime/wp-m2-05-vs-001-authorization-evidence.md#operation) |
| DevOps | Daily, as the owner login, run `python apps/api/manage.py expire_refusal_signals --settings=globiq.config.shared_synthetic` and `python apps/api/manage.py email_accounts purge-attempts --settings=globiq.config.shared_synthetic` |
| Frontend | The dependency findings below, and the screens in real browsers |
| QA | The formal scenarios of the contract. All are `NOT_RUN` |

**Frontend dependency findings** (`npm audit`, 2026-12-31). Nothing was upgraded here.

| Package | Highest | What it means here |
| --- | --- | --- |
| `react-router-dom` 6.30.6 (`react-router`) | high | Ships to the browser. Slow matching of crafted paths, and open redirects through `<Link>`, `useNavigate` and `redirect()`. npm offers 7.18.8, a new major version. The destination after sign-in already comes from a fixed list |
| `vite` 5.4.21 | critical | Build tool, not part of the built site. The finding is about a development server on a network. Never expose `npm run dev` or `vite preview` in a shared environment. npm offers 8.4.6, a new major version |
| `esbuild` | moderate | Development server only. Comes with `vite` |

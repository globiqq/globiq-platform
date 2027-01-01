# Session and context API for the web app (VS-001)

How to call the five `/auth/` routes and how to run them on your machine. The contract is [`packages/contracts/vs-001`](../../packages/contracts/vs-001/README.md) (IC-EP01-SESSION v3.1.0 and IC-EP03-CONTEXT v1.1.0). If this page and the contract differ, the contract wins.

## Routes

| Route | Send | Success | Refusals |
| --- | --- | --- | --- |
| `GET /auth/csrf/` | nothing | 200 `{"csrfToken"}`, CSRF cookie | 500, 503 |
| `POST /auth/login/` | `X-CSRFToken`, JSON with exactly `email` and `password` | 204, no body, session and CSRF cookies | 400, 401, 403, 429 with `Retry-After`, 500, 503 |
| `GET /auth/session/` | nothing | 200 `{"userId"}` and `X-Globiq-Session-Binding` | 401, 500, 503 |
| `GET /auth/context/` | nothing | 200 `ACTIVE` or `NO_ACTIVE_MEMBERSHIP`, and `X-Globiq-Session-Binding` | 401, conditional 403, 500, 503 |
| `POST /auth/logout/` | `X-CSRFToken`, `X-Globiq-Expected-Session-Binding`, no body, no query | 204, no body, **no cookie change** | 400, 401, 403, 412, 500, 503 |

Every refusal is `{"error": {"code", "message"}}`. Branch on `code`, never on `message`.

What the client must do:

* Read a new CSRF token after every sign-in. The older one gets 403.
* Read `GET /auth/session/` after a 204 sign-in. The 204 names no user.
* Keep the binding in memory only, and send back the one that belongs to the page that is signing out. A 412 means that the browser now holds another session: read the session again, and do not repeat the sign-out by itself.
* After a sign-out the browser still sends the old cookie. The server answers 401. This is expected.
* The cookies are HttpOnly and `__Host-`, so scripts cannot read them and they work over HTTPS only.
* Remove outer ASCII spaces from the typed email before sending it. The server refuses them with 400. Never change the password.
* `Retry-After` is a whole number of seconds. A session lasts at most one hour, and no request extends it.

### Session → Context → Session

1. Keep the page neutral. Read `GET /auth/session/`, then `GET /auth/context/`, then `GET /auth/session/` again in that order, using the same browser session. Start no domain, widget, profile, counter or AI reads. Keep nested loaders and server rendering behind the same guard.
2. Before applying an active, no-workspace or restricted answer, validate the complete envelopes and headers. Require the same numeric user ID from both successful session reads and exactly one identical canonical binding on all three answers. The binding is the 43-character unpadded base64url value defined by the [binding schema](../../packages/contracts/vs-001/contracts/http/session-binding.v1.schema.json). Missing, repeated, malformed or different values never open the workspace. Even the same user signing in again has a different binding.
3. Discard a mixed chain and allow one automatic restart per cycle. A current context 401 clears private state and starts or joins one authoritative session check. Only a current session 401 confirms sign-out. A valid session needs a fresh consistent context before private state returns. An outage, invalid answer or unbound 403 means unavailable. No retry sends credentials or repeats a sign-out.
4. Check the request generation before **any** handler, including errors, 401 and 412. Drop late answers without changing newer state. A current logout 412 immediately conceals the page and starts one fresh chain. Never target the replacement session with an automatic logout. A hard invalidation clears the page first and permits one replacement after the running chain ends. Ordinary triggers join the running chain. Allow one chain per tab with a ten-second deadline for the whole chain.
5. Revalidate on focus, visibility, pageshow, a cross-tab hint and every 30 seconds from the end of the last visible check. A hidden tab neither shows private state nor polls. Clear restored pages before display. Cross-tab messages only request revalidation and carry no identity. Keep responses and bindings in tab memory only, out of logs, persistent storage and service-worker caches. Only logout sends a binding back. It grants no authority.

### The organization context

```json
{"status": "ACTIVE", "organization": {"id": "<uuid>", "name": "Nile Trade"},
 "membership": {"id": "<uuid>", "status": "ACTIVE", "operationalRole": "REVIEWER", "adminGrant": false, "revision": 2}}
{"status": "NO_ACTIVE_MEMBERSHIP", "organization": null, "membership": null}
```

| Answer | What the client does |
| --- | --- |
| 200 `ACTIVE` | Opens only after the full chain above. An active membership with neither role nor grant gets a restricted shell with its organization. The context authorizes nothing: every private request is still decided on its own. |
| 200 `NO_ACTIVE_MEMBERSHIP` | Shows the no-workspace state and keeps the session. A missing, suspended and removed membership are the same bytes. Do not guess which one it is. |
| 401 `AUTHENTICATION_REQUIRED` | Clears private state and reads `GET /auth/session/` once. Only a 401 from there leads to sign-in. |
| 403 `CONTEXT_ACCESS_DENIED` | Only a confirmed matching chain shows restricted. An absent or invalid binding means unavailable. |
| 503 `CONTEXT_UNAVAILABLE` or `CONTEXT_INCONSISTENT`, 500 | Shows that the context is unavailable. Never shows "no workspace", and never signs out. |

* `operationalRole` is `VIEWER`, `CONTRIBUTOR`, `REVIEWER` or `null`. `adminGrant` is a separate boolean. Neither follows from the other, and there is no `ADMIN` role.
* `revision` belongs to one `membership.id`. Do not compare revisions of two memberships.
* An organization, role or user in the address or a header is ignored. It selects nothing and causes no error.
* Do not store the answer. Clear it when the session or its binding changes, and drop an answer that belongs to an earlier one.

The contract does not describe a method that a route does not support: the answer is 405 with the framework's `{"detail"}` body.

## Run it locally

You need Python with [`requirements.lock`](requirements.lock) installed and the PostgreSQL 17 programs. No PostgreSQL service is used or changed. The script makes its own database in `.devenv/identity-server-vs001/`, which Git ignores.

```sh
python scripts/dev/identity_server.py --port 8000
```

If `initdb` is not on the path, set `GLOBIQ_LOCAL_PG_BIN` first, for example to `C:\Program Files\PostgreSQL\17\bin`. The launcher uses a fresh path because the unpublished 0018 schema changed during audit. Earlier local clusters are left untouched. The accounts and their generated password are in `.devenv/identity-server-vs001/accounts.json`:

| Account | Use |
| --- | --- |
| `sara@example.test` | Nile Trade, `REVIEWER`, no Admin Grant, revision 2 |
| `laila@example.test` | Nile Trade, `VIEWER` |
| `omar@example.test` | Delta Foods, `CONTRIBUTOR`. With `sara`: a change of person and of company |
| `ahmed@example.test` | Nile Trade, Admin Grant and no role |
| `huda@`, `karim@example.test` | founders of Nile Trade and Delta Foods: `CONTRIBUTOR` and Admin Grant |
| `nour@`, `samir@`, `rami@example.test` | no membership, a suspended one and a removed one: the same `NO_ACTIVE_MEMBERSHIP` |
| `dina@example.test` | the 403 of a restricted member |
| `locked@`, `inactive@`, `pending@example.test` | the same neutral 401 as a wrong password |

`accounts.json` also lists, under `contexts`, what each account must see after the seed. The identifiers are random on each machine. A second start keeps the data, and a database of increment 1 gets the new accounts and companies.

Use a separate local checkout or disposable QA workspace per operator, with a private cluster, unique ports and separate browser profiles. Never point these fixtures at a shared database, use a real account or copy the generated password into a PR. The automated PostgreSQL developer check creates and removes its own temporary cluster. The interactive launcher reuses its private state. Changing ports alone does not create another cluster.

Two things here exist only for this local server. The product has no rule that restricts a member, so the script installs one for `dina`. No product command gives a second Admin Grant or removes a role, so the script writes that row for `ahmed`. Thus `ahmed` gets ACTIVE with a null operational role and an independent administrative grant. He is distinct from the synthetic restricted account. The launcher gives `dina` a bound 403. The unbound example is exercised only by an isolated test permission before user resolution. Neither restriction exists in normal product settings. A failed or indeterminate policy never permits a read. For the 503 and 500 answers use the published examples in `packages/contracts/vs-001/examples/http/responses.json`: the script has no switch for an outage.

To watch a change of role or status:

1. Sign in as `laila` in one browser profile and complete the entry chain. Note `organization.id`, `membership.id` and `membership.revision`. No route lists the members of a company.
2. Sign in as `huda` in a second profile. Send `POST /membership/organizations/<organization.id>/members/<membership.id>/role/` with `X-CSRFToken` and `{"revision": <the revision you read>, "role": "REVIEWER"}`. For a suspension send `{"revision": <...>, "status": "SUSPENDED"}` to `/status/` instead.
3. Repeat the full entry chain as `laila`. The role is new and the revision is one higher. After a suspension the answer is `NO_ACTIVE_MEMBERSHIP`.

An old revision gets 409. Protected membership and trade authorization failures use IC-EP04-071. Read `error.code` for 401 `AUTHENTICATION_REQUIRED`, 404 `RESOURCE_NOT_AVAILABLE` and independent 503 `AUTHORIZATION_UNAVAILABLE`. A 401 can occur while waiting for a lock. Clear the private view and confirm through the current session read. An outage does not confirm sign-out. Owner validation and conflict responses may still use `detail`. Preserve the logout 412 binding mismatch and revalidate without replaying the command. From a browser they need their own proxy entry: repeat the `/auth` entry below for `/membership`, on your machine only. `--reset` brings the seeded state back.

`--session-seconds 60` gives a short session to test its end. `--reset` starts again with an empty database. That also clears the attempt limits.

In another terminal, `python tests/integration/vs001_session/live_smoke.py` checks the running server.

### The browser needs HTTPS on the same origin

The web app must reach `/auth` through its own HTTPS origin. For Vite, the settings that the server expects are:

```js
server: {
  https: { /* a local certificate */ },
  proxy: { '/auth': {
    target: 'http://127.0.0.1:8000', changeOrigin: false, xfwd: false,
    configure(proxy) {
      proxy.on('proxyReq', (out, req) => {
        for (const name of out.getHeaderNames()) {
          if (name === 'forwarded' || name.startsWith('x-forwarded-')) out.removeHeader(name)
        }
        out.setHeader('X-Forwarded-For', req.socket.remoteAddress)
        out.setHeader('X-Forwarded-Proto', req.socket.encrypted ? 'https' : 'http')
      })
    },
  } },
}
```

`changeOrigin: false` keeps the `Host` of the page, which the CSRF check compares with `Origin`. The proxy must replace forwarded headers from the client using its own socket. Only trusted peers may report HTTPS. Combined protocol values are discarded. Keep the upstream private. Local loopback trust assumes a single-user development machine. This proxy configuration was exercised with Vite 5.4.21 over loopback TLS and Django WSGI. The actual frontend and browser remain untested.

Run `python tests/integration/vs001_session/developer_postgres.py` in the existing API environment for a fresh temporary PostgreSQL 17 cluster, HTTP smoke, membership races, context answers and separate account and migration checks. It takes a few minutes. It deletes only its temporary data. No hosted runner is invoked.

## Deployment settings

The shared synthetic environments have their own settings, `globiq.config.shared_synthetic`. See the [DevOps handoff](../../docs/07-operations/vs-001-devops-handoff.md).

| Variable | Meaning |
| --- | --- |
| `GLOBIQ_TRUSTED_PROXIES` | Comma-separated networks of our own proxies. Empty by default. Only these may report a client address or HTTPS. Without it, everyone behind one proxy shares one source limit. |
| `GLOBIQ_TENANT_PROOF_KEY` | Random secret of at least 32 bytes that signs the company of each transaction. Without it, or before `python manage.py provision_tenant_isolation` ran as a database administrator with the same key, sign-in works but every context and private read answers 503. See the [tenant isolation record](../../evidence/product-runtime/wp-m2-06-vs-001-tenant-isolation.md#preparing-a-database). |

Rotating `GLOBIQ_SECRET_KEY` ends every session and restarts the attempt counters.

## Accounts from before email sign-in

Migration 0018 adds the email and attempt tables, adds a nullable unique binding to session grants and widens security event actions. It copies no address, because no stored address was ever verified. Until an account is enrolled, it cannot sign in, and every session from before the migration is refused.

```sh
python manage.py email_accounts report                       # user numbers and states, never an address
python manage.py email_accounts enroll --file verified.json  # {"<user id>": "<verified address>"}, all or nothing
python manage.py email_accounts purge-attempts               # failures that no limit counts any more
```

Two accounts that store one address stay out until a person resolves both. Nothing is picked or merged.

"""Smoke test of a shared synthetic environment through its public HTTPS origin. Standard library only.

    python scripts/dev/shared_smoke.py --origin https://<host> --accounts <private folder>/accounts.json [--ca-file ca.pem]

For each synthetic person of the seed: the page, sign-in, session, context, session, sign-out, and the refusal after it.
It changes nothing except sessions and their security events, and makes no failed sign-in, so it can run again at any
time. A changed role or status shows as a failure until the environment is seeded again. It runs no script of the page:
the screens themselves need a browser.
"""
import argparse
import http.client
import json
from pathlib import Path
import re
import ssl
import sys
from urllib.parse import urlsplit

SESSION, CSRF = "__Host-globiq-session", "__Host-globiq-csrf"
checks = 0


def check(condition, message):
    global checks
    checks += 1
    if not condition:
        sys.exit(f"FAILED: {message}")


class Browser:
    def __init__(self, origin, tls):
        self.origin, self.jar, address = origin, {}, urlsplit(origin)
        self.connection = http.client.HTTPSConnection(address.hostname, address.port or 443, timeout=30, context=tls)

    def send(self, method, path, body=None, headers=()):
        sent = {"Origin": self.origin, **dict(headers)}
        if self.jar:
            sent["Cookie"] = "; ".join(f"{name}={value}" for name, value in self.jar.items())
        if body is not None:
            sent["Content-Type"] = "application/json"
        self.connection.request(method, path, None if body is None else json.dumps(body), sent)
        answer = self.connection.getresponse()
        return answer.status, answer.read(), answer.headers

    def api(self, method, path, body=None, headers=()):
        status, content, answer = self.send(method, path, body, headers)
        def tokens(name):
            return {item.strip().lower() for line in answer.get_all(name, []) for item in line.split(",")}

        check("no-store" in tokens("Cache-Control") and "cookie" in tokens("Vary"),
              f"{path}: no-store or Vary: Cookie did not reach the browser")
        for line in answer.get_all("Set-Cookie") or []:
            name, value = line.split(";")[0].split("=", 1)
            check({part.strip().lower() for part in line.split(";")[1:]} == {"httponly", "path=/", "samesite=lax", "secure"},
                  f"{path}: the attributes of the cookie {name}")
            self.jar[name] = value
        return status, json.loads(content) if content else None, answer

    def token(self):
        status, body, _ = self.api("GET", "/auth/csrf/")
        check(status == 200, f"CSRF token: {status}")
        return body["csrfToken"]


def page(browser):
    """The built site, from the web server and not from the API."""
    for path in ("/sign-in", "/dashboard"):
        status, content, answer = browser.send("GET", path)
        check(status == 200 and answer.get_content_type() == "text/html" and b'id="root"' in content, f"page {path}: {status}")
        check("frame-ancestors" in answer.get("Content-Security-Policy", ""), f"page {path}: frame-ancestors is missing")
    script = re.search(rb'<script[^>]+src="(/[^"]+)"', content)
    status, _, answer = browser.send("GET", script[1].decode()) if script else (None, None, None)
    check(status == 200 and "javascript" in answer.get_content_type(), "the script of the page")


def journey(browser, email, password, expected):
    check(browser.api("GET", "/auth/session/")[0] == 401, "a session before sign-in")
    credentials = {"email": email, "password": password}
    foreign = browser.api("POST", "/auth/login/", credentials,
                          {"X-CSRFToken": browser.token(), "Origin": "https://foreign.example"})
    check((foreign[0], foreign[1]["error"]["code"]) == (403, "CSRF_REJECTED"), "a sign-in from another origin")
    status = browser.api("POST", "/auth/login/", credentials, {"X-CSRFToken": browser.token()})[0]
    check(status == 204 and set(browser.jar) == {SESSION, CSRF}, f"sign-in of {email}: {status}")
    chain = [browser.api("GET", f"/auth/{route}/") for route in ("session", "context", "session")]
    check([answer[0] for answer in chain] == [200] * 3, f"session, context, session of {email}: {[a[0] for a in chain]}")
    bindings = {tuple(answer[2].get_all("X-Globiq-Session-Binding") or ()) for answer in chain}
    check(len(bindings) == 1 and len(next(iter(bindings))) == 1 and next(iter(bindings))[0].strip()
          and chain[0][1] == chain[2][1], "one nonempty session binding")
    context, binding = chain[1][1], next(iter(bindings))[0]
    if expected["organization"] is None:
        check(context == {"status": "NO_ACTIVE_MEMBERSHIP", "organization": None, "membership": None},
              f"no workspace for {email}")
    else:
        found = {"status": 200, "organization": context["organization"]["name"],
                 **{key: context["membership"][key] for key in ("operationalRole", "adminGrant", "revision")}}
        check(found == expected and context["status"] == "ACTIVE", f"workspace of {email}: {found}")
    status = browser.api("POST", "/auth/logout/", None,
                         {"X-CSRFToken": browser.token(), "X-Globiq-Expected-Session-Binding": binding})[0]
    check(status == 204, f"sign-out of {email}: {status}")
    check([browser.api("GET", f"/auth/{route}/")[0] for route in ("session", "context")] == [401] * 2, "after sign-out")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--origin", required=True)
    parser.add_argument("--accounts", type=Path, required=True)
    parser.add_argument("--ca-file", help="the authority of a private certificate. The certificate is always checked.")
    args = parser.parse_args()
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+(:[0-9]+)?", args.origin):
        parser.error("--origin must be https://<host>[:port]")
    accounts = json.loads(args.accounts.read_text(encoding="utf-8"))
    check(isinstance(accounts.get("contexts"), dict) and len(accounts["contexts"]) == 10,
          "the shared seed must contain all ten sign-in journeys")
    tls = ssl.create_default_context(cafile=args.ca_file)
    page(Browser(args.origin, tls))
    for path in ("/health/live", "/health/ready", "/membership/", "/api/v1/trade-cases", "/auth/unknown/"):
        status, content, headers = Browser(args.origin, tls).send("GET", path)
        check(status in (403, 404) or (status == 200 and headers.get_content_type() == "text/html"
                                      and b'id="root"' in content), f"{path} must not reach the API")
    for email, expected in accounts["contexts"].items():
        journey(Browser(args.origin, tls), email, accounts["password"], expected)
    print(json.dumps({"result": "passed", "checks": checks, "people": len(accounts["contexts"])}))


if __name__ == "__main__":
    main()

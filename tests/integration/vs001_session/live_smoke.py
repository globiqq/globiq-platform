"""Drive the running local session server over real HTTP and a real local PostgreSQL.

    python scripts/dev/identity_server.py                       # in one terminal
    python tests/integration/vs001_session/live_smoke.py        # in another; standard library only

It plays the HTTPS proxy: it sets Host, Origin, X-Forwarded-Proto and X-Forwarded-For. Each run uses its own synthetic
client addresses, so a run does not meet the attempt limits of an earlier one; unknown addresses are random. This is a
developer check of one local machine. It is NOT product evidence and does not replace the hosted suites.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import http.client
import json
from pathlib import Path
import secrets

ROOT = Path(__file__).resolve().parents[3]
SESSION, CSRF = "__Host-globiq-session", "__Host-globiq-csrf"
HOST = "localhost:5173"
checks = 0


def check(condition, message):
    global checks
    checks += 1
    if not condition:
        raise SystemExit(f"FAILED: {message}")


class Browser:
    def __init__(self, port, source):
        self.port, self.source, self.jar = port, source, {}

    def send(self, method, path, body=None, headers=()):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        connection.putrequest(method, path, skip_host=True)
        data = b"" if body is None else json.dumps(body).encode()
        lines = [("Host", HOST), ("X-Forwarded-Proto", "https"), ("X-Forwarded-For", self.source),
                 ("Origin", f"https://{HOST}"), ("Content-Length", str(len(data)))]
        if body is not None:
            lines.append(("Content-Type", "application/json"))
        if self.jar:
            lines.append(("Cookie", "; ".join(f"{k}={v}" for k, v in self.jar.items())))
        for name, value in (*lines, *headers):
            connection.putheader(name, value)
        connection.endheaders(data)
        response = connection.getresponse()
        content = response.read()
        cookies = [value.strip() for value in response.headers.get_all("Set-Cookie") or []]
        check("no-store" in response.headers["Cache-Control"] and "Cookie" in response.headers["Vary"],
              f"{method} {path}: boundary headers")
        for line in cookies:
            name, value = line.split(";")[0].split("=", 1)
            attributes = {part.strip().lower() for part in line.split(";")[1:]}
            check(attributes == {"httponly", "path=/", "samesite=lax", "secure"}, f"cookie attributes: {attributes}")
            self.jar[name] = value
        return response.status, json.loads(content) if content else None, response.headers, cookies

    def token(self):
        return [("X-CSRFToken", self.send("GET", "/auth/csrf/")[1]["csrfToken"])]

    def login(self, email, password, headers=None):
        return self.send("POST", "/auth/login/", {"email": email, "password": password},
                         self.token() if headers is None else headers)

    def session(self):
        status, body, headers, cookies = self.send("GET", "/auth/session/")
        check(not cookies, "a session read wrote a cookie")
        return status, body, headers.get("X-Globiq-Session-Binding")

    def logout(self, *bindings, headers=None):
        extra = [("X-Globiq-Expected-Session-Binding", value) for value in bindings]
        status, body, answer, cookies = self.send("POST", "/auth/logout/", None, extra + (headers or self.token()))
        check(not cookies and answer.get("X-Globiq-Session-Binding") is None, "a sign-out wrote a cookie or binding")
        return status, body["error"]["code"] if body else None


def main(state=ROOT / ".devenv/identity-server-vs001", port=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8000)
    port = port or parser.parse_args().port
    accounts = json.loads((state / "accounts.json").read_text(encoding="utf-8"))
    password = accounts["password"]
    network = f"2001:db8:{secrets.token_hex(2)}:{secrets.token_hex(2)}::"

    def browser(number):
        return Browser(port, f"{network}{number:x}")

    first = browser(1)
    check(first.session()[:2] == (401, {"error": {"code": "AUTHENTICATION_REQUIRED",
                                                  "message": "A valid authenticated session is required."}}), "no session")
    old_token = first.token()
    status, body, _, cookies = first.login("Sara@Example.TEST", password, old_token)
    check((status, body, len(cookies)) == (204, None, 2), "sign-in")
    status, body, binding = first.session()
    check(status == 200 and list(body) == ["userId"] and len(binding) == 43, "session read")
    sara, first_cookie = body["userId"], first.jar[SESSION]

    # Another person, then the first person again: every sign-in ends the presented session and has its own binding.
    check(first.login("omar@example.test", password)[0] == 204, "account switch")
    status, body, second = first.session()
    check(status == 200 and body["userId"] != sara and second != binding, "the other person has another session")
    replay = browser(2)
    replay.jar = {SESSION: first_cookie}
    check(replay.session()[0] == 401, "the replaced cookie is refused")
    check(first.login("sara@example.test", password)[0] == 204 and first.session()[2] not in (binding, second),
          "a fresh binding for the same person")
    third = first.session()[2]

    # The workspace of each synthetic person, as the seed declares it. The same binding as the session read.
    shapes = set()
    for number, (email, expected) in enumerate(accounts["contexts"].items(), 20):
        person = browser(number)
        check(person.login(email, password)[0] == 204, f"sign-in of {email}")
        initial_status, initial_user, initial_binding = person.session()
        hint = "" if number % 2 else "?organization_id=7f000000-0000-4000-8000-000000000001&adminGrant=true"
        status, body, headers, cookies = person.send("GET", f"/auth/context/{hint}", None, [("X-Role", "REVIEWER")])
        check(status == expected["status"] and not cookies, f"context of {email}: {status}")
        final_status, final_user, final_binding = person.session()
        check(initial_status == final_status == 200 and initial_user == final_user and bool(initial_binding)
              and initial_binding == final_binding and headers.get_all("X-Globiq-Session-Binding") == [final_binding],
              f"session-context-session mismatch for {email}")
        if status == 403:
            check(body == {"error": {"code": "CONTEXT_ACCESS_DENIED",
                                     "message": "Access to the requested context is denied."}}, "restricted member")
        elif expected["organization"] is None:
            shapes.add(json.dumps(body))
        else:
            found = {"status": 200, "organization": body["organization"]["name"],
                     **{key: body["membership"][key] for key in ("operationalRole", "adminGrant", "revision")}}
            check(found == expected and body["status"] == body["membership"]["status"] == "ACTIVE",
                  f"workspace of {email}: {found}")
    check(shapes == {'{"status": "NO_ACTIVE_MEMBERSHIP", "organization": null, "membership": null}'},
          "missing, suspended and removed look the same")
    status, body, headers, _ = browser(40).send("GET", "/auth/context/")
    check((status, body["error"]["code"], headers.get("X-Globiq-Session-Binding"))
          == (401, "AUTHENTICATION_REQUIRED", None), "context without a session")

    # Sign-out: the order of the checks, then exactly one revocation.
    check(first.logout(third, headers=old_token) == (403, "CSRF_REJECTED"), "a token from before a sign-in")
    for wrong in ((), ("",), (third, third), (f"{third}, {third}",), (third[:-1],), (third + "=",)):
        check(first.logout(*wrong) == (400, "INVALID_REQUEST"), f"binding header {len(wrong)}")
    check(first.logout(binding) == (412, "SESSION_BINDING_MISMATCH"), "the binding of an earlier sign-in")
    check(first.session()[0] == 200, "a refused sign-out changed the session")
    other_device = browser(3)
    check(other_device.login("sara@example.test", password)[0] == 204, "second device")
    check(first.logout(third) == (204, None), "sign-out")
    check(first.session()[0] == 401 and first.logout(third) == (401, "AUTHENTICATION_REQUIRED"), "after sign-out")
    check(other_device.session()[0] == 200, "the other device keeps its session")

    # One neutral refusal, whatever the reason.
    refusals = [browser(4).login(email, value)[:2] for email, value in (
        ("sara@example.test", password + " "), ("locked@example.test", password), ("inactive@example.test", password),
        ("pending@example.test", password), (f"nobody-{secrets.token_hex(6)}@example.test", password))]
    check(all(answer == refusals[0] and answer[0] == 401 for answer in refusals), "neutral refusals")
    check(browser(4).send("POST", "/auth/login/", {"username": "sara", "password": password},
                          browser(4).token())[0] == 403, "a token without its cookie")

    # The email limit, with parallel guesses and changing letter case. Then the source limit.
    target = f"target-{secrets.token_hex(6)}@example.test"
    guess = [browser(100 + n) for n in range(24)]
    tokens = [client.token() for client in guess]
    with ThreadPoolExecutor(12) as pool:
        answers = list(pool.map(lambda n: guess[n].login(target.upper() if n % 2 else target, "wrong", tokens[n]),
                                range(24)))
    counted = [answer[0] for answer in answers]
    check((counted.count(401), counted.count(429)) == (10, 14), f"parallel guesses for one address: {counted}")
    wait = next(answer[2]["Retry-After"] for answer in answers if answer[0] == 429)
    check(wait.isdecimal() and 0 < int(wait) <= 900, f"Retry-After {wait}")
    crowd = browser(5)
    token = crowd.token()
    with ThreadPoolExecutor(12) as pool:
        counted = list(pool.map(lambda _: crowd.login(f"x-{secrets.token_hex(6)}@example.test", "wrong", token)[0],
                                range(60)))
    check((counted.count(401), counted.count(429)) == (50, 10), f"parallel guesses from one source: {counted}")
    check(crowd.login("omar@example.test", password)[0] == 429, "a right password at the source limit")
    check(browser(6).login("omar@example.test", password)[0] == 204, "another source")
    print(json.dumps({"checks": checks, "result": "passed", "class": "LOCAL_DEVELOPER_CHECK, not product evidence"}))


if __name__ == "__main__":
    main()

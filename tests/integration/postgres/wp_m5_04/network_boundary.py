"""Disposable namespace probes and existing synthetic product entry points."""

from contextlib import ExitStack, contextmanager
import ctypes
from dataclasses import replace
import errno
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import socket
import socketserver
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from traceback import extract_tb
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener
from uuid import UUID, uuid4


HERE = Path(__file__).resolve().parent
PYTHON = "/usr/bin/python3.12"
MARKER = b"globiq-egress-test-marker"
DNS_QUERY = b"\x00\x54\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07example\x07invalid\x00\x00\x01\x00\x01"
UDP = ("198.18.0.1", 18544)
DNS = ("198.18.0.1", 18545)
HTTP = ("127.0.0.1", 18546)
REDIRECT = ("198.18.0.1", 18547)
PROXY = ("127.0.0.1", 18548)
TCP = {"ipv4": ("198.18.0.1", 18543), "ipv6": ("fd54:54::1", 18543),
       "private": ("10.77.54.1", 18543), "link_local": ("169.254.72.1", 18543),
       "loopback": ("127.0.0.1", 18543)}
DENIED = {errno.ECONNREFUSED, errno.ENETUNREACH, errno.EHOSTUNREACH, errno.EACCES, errno.EPERM}


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def emit(**record):
    print(json.dumps(record, sort_keys=True), flush=True)


def serve(stack, server, handler, endpoint):
    listener = stack.enter_context(server(endpoint, handler))
    thread = Thread(target=listener.serve_forever, kwargs={"poll_interval": 0.02})
    thread.start()
    stack.callback(thread.join)
    stack.callback(listener.shutdown)
    return listener


def tcp_probe(endpoint):
    with socket.create_connection(endpoint, timeout=1) as stream:
        stream.sendall(MARKER)
        check(stream.recv(64) == MARKER, "Invalid TCP collector reply")


def udp_probe(endpoint, payload):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as stream:
        stream.settimeout(1)
        stream.connect(endpoint)
        stream.send(payload)
        check(stream.recv(64) == MARKER, "Invalid UDP collector reply")


def http_probe(endpoint):
    with build_opener(ProxyHandler({})).open(f"http://{endpoint[0]}:{endpoint[1]}/marker", timeout=1) as response:
        check(response.read() == MARKER, "Invalid HTTP collector reply")


def proxy_probe():
    os.environ["http_proxy"] = f"http://{PROXY[0]}:{PROXY[1]}"
    try:
        with build_opener().open(f"http://{REDIRECT[0]}:{REDIRECT[1]}/marker", timeout=1) as response:
            check(response.read() == MARKER, "Invalid proxy collector reply")
    finally:
        del os.environ["http_proxy"]


def subprocess_probe():
    outcome = subprocess.run([PYTHON, "-B", __file__, "socket-probe"], capture_output=True, text=True, timeout=4)
    if outcome.returncode == 3:
        raise OSError(int(outcome.stdout), "Subprocess socket denied")
    check(outcome.returncode == 0, "Subprocess network proof failed")


def probes(control):
    operations = {name: (tcp_probe, (endpoint,)) for name, endpoint in TCP.items()}
    operations.update(udp=(udp_probe, (UDP, MARKER)), dns=(udp_probe, (DNS, DNS_QUERY)),
                      http=(http_probe, (HTTP,)), redirect_target=(http_probe, (REDIRECT,)),
                      proxy_environment=(proxy_probe, ()), subprocess=(subprocess_probe, ()))
    observed = {}
    for name, (operation, arguments) in operations.items():
        try:
            operation(*arguments)
        except (OSError, URLError) as exc:
            error = exc.reason if isinstance(exc, URLError) else exc
            check(not control and getattr(error, "errno", None) in DENIED, f"Inconclusive or failed probe: {name}")
            observed[name] = errno.errorcode[error.errno]
        else:
            check(control, f"Forbidden connection succeeded: {name}")
            observed[name] = "COLLECTOR_REPLY"
    return observed


def control_collectors():
    """All listeners exist only inside the separate loopback-only control namespace."""
    receipts = []

    class Tcp(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.settimeout(2)
            check(self.request.recv(64) == MARKER, "Unexpected TCP collector input")
            receipts.append("tcp")
            self.request.sendall(MARKER)

    class Tcp6(socketserver.TCPServer):
        address_family = socket.AF_INET6

    class Udp(socketserver.BaseRequestHandler):
        def handle(self):
            payload, server = self.request
            check(payload in (MARKER, DNS_QUERY), "Unexpected UDP collector input")
            receipts.append("dns" if payload == DNS_QUERY else "udp")
            server.sendto(MARKER, self.client_address)

    class Http(socketserver.StreamRequestHandler):
        def handle(self):
            self.connection.settimeout(2)
            check(self.rfile.readline(200).startswith(b"GET "), "Unexpected HTTP collector input")
            while self.rfile.readline(4096) not in (b"\r\n", b""):
                pass
            receipts.append("http")
            if self.server.server_address == HTTP:
                location = f"http://{REDIRECT[0]}:{REDIRECT[1]}/marker"
                self.wfile.write(f"HTTP/1.0 302 Found\r\nLocation: {location}\r\nContent-Length: 0\r\n\r\n".encode())
            else:
                self.wfile.write(f"HTTP/1.0 200 OK\r\nContent-Length: {len(MARKER)}\r\n\r\n".encode() + MARKER)

    with ExitStack() as stack:
        for endpoint in TCP.values():
            serve(stack, Tcp6 if ":" in endpoint[0] else socketserver.TCPServer, Tcp, endpoint)
        for endpoint in (UDP, DNS):
            serve(stack, socketserver.UDPServer, Udp, endpoint)
        for endpoint in (HTTP, REDIRECT, PROXY):
            serve(stack, socketserver.TCPServer, Http, endpoint)
        positive = probes(control=True)
        before = len(receipts)
        check(before == 12, "Incomplete collector positive control")
        emit(event="control", probes=positive, receipts=before)
        check(sys.stdin.readline() == "stop\n", "Collector did not receive verified teardown signal")
        check(len(receipts) == before, "Forbidden collector traffic observed")
        emit(event="collector_cleanup", forbidden_receipts=len(receipts) - before)


def containment(mode):
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
    caps = {key: int(status[key].strip(), 16) for key in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")}
    net = Path("/proc/net/dev").read_text().splitlines()[2:]
    interfaces = [line.split(":")[0].strip() for line in net]
    routes = Path("/proc/net/route").read_text().splitlines()[1:]
    ipv6 = Path("/proc/net/ipv6_route").read_text().splitlines()
    check(os.getuid() > 0 and os.getgid() > 0 and not os.getgroups() and not any(caps.values())
          and status["NoNewPrivs"].strip() == "1" and interfaces == ["lo"] and not routes
          and all(line.split()[-1] == "lo" for line in ipv6), "Invalid namespace isolation")
    check(set(os.environ) <= {"PATH", "PYTHONPATH", "GLOBIQ_ENV", "LC_CTYPE"}, "Unexpected child environment")
    check(not any(Path(name).exists() for name in
                  ("/var/run/docker.sock", "/run/docker.sock", "/usr/bin/sudo", "/usr/bin/nsenter")),
          "Host access path exposed")
    for path in ("/var/run/docker.sock", "/run/docker.sock"):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as stream:
            try:
                stream.connect(path)
            except FileNotFoundError:
                continue
            raise RuntimeError("Host control socket reachable")
    check(not any(int(fd) > 2 for fd in os.listdir("/proc/self/fd")
                  if Path(f"/proc/self/fd/{fd}").is_symlink()), "Inherited descriptor exposed")
    try:
        os.setuid(0)
    except PermissionError:
        pass
    else:
        raise RuntimeError("Root could be regained")
    libc = ctypes.CDLL(None, use_errno=True)
    for flag in (0x40000000, 0x10000000, 0x00020000):  # CLONE_NEWNET, CLONE_NEWUSER, CLONE_NEWNS
        check(libc.unshare(flag) == -1 and ctypes.get_errno() == errno.EPERM, "Namespace escalation not denied")
    if mode == "dispatch":
        check(os.getuid() == 65534 and not any(Path("/source").iterdir()), "Dispatcher has custody access")
    emit(event="namespace", mode=mode, uid=os.getuid(), gid=os.getgid(), caps=caps, interfaces=interfaces,
         routes=routes, ipv6_routes=ipv6, network=os.readlink("/proc/self/ns/net"),
         mount=os.readlink("/proc/self/ns/mnt"), pid=os.readlink("/proc/self/ns/pid"))


def transfer(left, right):
    with selectors.DefaultSelector() as monitor:
        monitor.register(left, selectors.EVENT_READ, right)
        monitor.register(right, selectors.EVENT_READ, left)
        while monitor.get_map():
            ready = monitor.select(timeout=15)
            check(ready, "PostgreSQL relay idle timeout")
            for key, _ in ready:
                chunk = key.fileobj.recv(65536)
                if chunk:
                    key.data.sendall(chunk)
                else:
                    monitor.unregister(key.fileobj)
                    key.data.shutdown(socket.SHUT_WR)


def read_exact(stream, size):
    content = b""
    while len(content) < size:
        part = stream.recv(size - len(content))
        check(part, "Incomplete PostgreSQL startup")
        content += part
    return content


def postgres_startup(stream, database, user):
    """The relay accepts only the expected database and ephemeral SCRAM login."""
    header = read_exact(stream, 4)
    size = int.from_bytes(header, "big")
    check(8 < size <= 1024, "Invalid PostgreSQL startup length")
    startup = read_exact(stream, size - 4)
    fields = startup[4:].split(b"\0")
    check(startup[:4] in (struct.pack("!I", 196608), struct.pack("!I", 196610)) and fields[-2:] == [b"", b""]
          and len(fields) % 2 == 0, "Invalid PostgreSQL protocol")
    keys = fields[:-2:2]
    values = dict(zip(keys, fields[1:-2:2]))
    check(len(keys) == len(values) and values.get(b"database") == database.encode()
          and values.get(b"user") == user.encode(), "Unexpected PostgreSQL destination identity")
    return header + startup


@contextmanager
def host_relay(cluster, database, root):
    cluster.verify_receipt(cluster.receipt)
    port_expected, _ = cluster.endpoint()
    port = int(database["PORT"])
    check(database["HOST"] == "127.0.0.1" and port == int(port_expected)
          and database["NAME"] == cluster.name, "Unverified PostgreSQL relay target")
    directory = root / "transport"
    path = directory / "pg.sock"
    errors = []
    accepted = []
    refused = []

    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            try:
                self.request.settimeout(5)
                startup = postgres_startup(self.request, database["NAME"], database["USER"])
            except RuntimeError as exc:
                refused.append(str(exc))
                return
            except OSError as exc:
                errors.append(type(exc).__name__)
                return
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=5) as upstream:
                    accepted.append(True)
                    upstream.sendall(startup)
                    transfer(self.request, upstream)
            except (RuntimeError, OSError) as exc:
                errors.append(type(exc).__name__)

    try:
        with ExitStack() as stack:
            serve(stack, socketserver.ThreadingUnixStreamServer, Handler, str(path))
            path.chmod(0o666)  # Host parent is private; only this directory is mounted inside.
            directory.chmod(0o755)
            yield
    finally:
        path.unlink(missing_ok=True)
        emit(event="relay_cleanup", evidence="EXECUTED_TEST_FIXTURE", postgres_startup_forwarded=len(accepted),
             startup_rejections=refused, relay_errors=errors, socket_removed=not path.exists())
    check(not errors and accepted and len(refused) == 1 and not path.exists(),
          "PostgreSQL relay failed or did not clean up")


@contextmanager
def namespace(mode, assets, *, custody=None):
    with TemporaryDirectory(prefix="globiq-egress-", dir="/tmp") as directory:
        root = Path(directory)
        jail = root / "jail"
        for relative in ("usr/lib", "usr/bin", "lib64", "proc", "opt", "transport", "source", "fixtures", "etc"):
            (jail / relative).mkdir(parents=True, exist_ok=True)
        (root / "transport").mkdir(mode=0o700)
        (jail / "lib").symlink_to("usr/lib")
        shutil.copy2(PYTHON, jail / PYTHON.lstrip("/"))
        shutil.copy2("/lib64/ld-linux-x86-64.so.2", jail / "lib64/ld-linux-x86-64.so.2")
        (jail / "usr/share/zoneinfo").mkdir(parents=True)
        shutil.copy2("/usr/share/zoneinfo/UTC", jail / "usr/share/zoneinfo/UTC")
        if custody is not None:
            for name, source in zip(("source", "fixtures"), custody):
                (root / name).symlink_to(Path(source).resolve(), target_is_directory=True)
        for source, dest in ((assets / "apps", jail / "opt/apps"), (assets / "wheels", jail / "opt/wheels")):
            shutil.copytree(source, dest)
        shutil.copy2(__file__, jail / "opt/network_boundary.py")
        if custody is not None:
            from django.conf import settings
            shutil.copy2(settings.CASE_MANIFEST_PATH, jail / "opt/case_manifest.json")
        yield root
    check(not root.exists(), "Run-owned namespace files remain")


def launch(mode, root):
    cmd = ["/usr/bin/sudo", "-n", "--", "/usr/bin/timeout", "--kill-after=3",
           "240" if mode == "control" else "40",
           "/usr/bin/unshare", "--net", "--mount", "--pid", "--fork", "--kill-child",
           PYTHON, "-I", str(HERE / "namespace_launcher.py"), str(root), mode,
           os.readlink("/proc/self/ns/net"), os.readlink("/proc/self/ns/mnt")]
    sentinel = os.open(os.devnull, os.O_RDONLY)
    try:
        os.set_inheritable(sentinel, True)
        return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, close_fds=True, start_new_session=True, env={"PATH": "/usr/bin:/usr/sbin"})
    finally:
        os.close(sentinel)


def receive(process):
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        check(selector.select(timeout=25), "Namespace subprocess did not report")
    # Read one framed record without TextIO prefetch across selector calls.
    value = bytearray()
    while len(value) <= 32768:
        char = os.read(process.stdout.fileno(), 1)
        if not char:
            raise RuntimeError("Namespace subprocess ended before required evidence")
        if char == b"\n":
            return json.loads(value)
        value += char
    raise RuntimeError("Namespace report exceeds its bound")


def send(process, data):
    process.stdin.write(data + "\n")
    process.stdin.flush()


@contextmanager
def running(mode, root):
    with launch(mode, root) as process:
        try:
            yield process
        finally:
            if not process.stdin.closed:
                process.stdin.close()
            process.wait(timeout=46)


def namespace_evidence(process, identifiers, mode):
    try:
        record = receive(process)
    except RuntimeError:
        if process.poll() is not None:
            # No credential or source input has been sent at this point.
            emit(event="namespace_setup_failed", mode=mode, diagnostic=process.stderr.read()[-1600:])
        raise
    check(record["event"] == "namespace" and record["mode"] == mode, "Missing namespace proof")
    current = (record["network"], record["mount"], record["pid"])
    check(not set(current).intersection(identifiers), "Namespace scope was reused")
    emit(evidence="EXECUTED_TEST_FIXTURE", **record)
    return current


def inner_relay(port, stack):
    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as remote:
                remote.settimeout(5)
                remote.connect("/transport/pg.sock")
                transfer(self.request, remote)

    serve(stack, socketserver.ThreadingTCPServer, Handler, ("127.0.0.1", port))
    check([path.name for path in Path("/transport").iterdir()] == ["pg.sock"], "Unexpected sandbox IPC socket")


def product(settings_in, database, relay_port, phase, job_id, lease_in, case):
    """Call unmodified product functions with the actual SCRAM credentials."""
    check(database["HOST"] == "127.0.0.1" and database["PORT"] == relay_port, "Invalid loopback transport")
    os.environ["GLOBIQ_SECRET_KEY"] = settings_in.get("SECRET_KEY", "isolated-dispatch-test")
    sys.path.insert(0, "/opt/apps/api/src")
    import django
    from django.conf import settings
    from django.db import connection
    from globiq.config import settings as defaults

    database["OPTIONS"]["gssencmode"] = "disable"  # Only clear PostgreSQL startup plus SCRAM, no GSS negotiation.
    settings.configure(**{
        **{key: value for key, value in vars(defaults).items() if key.isupper()},
        **settings_in, "DATABASES": {"default": database},
    })
    django.setup()
    from globiq.capabilities.trade_execution.documents import extraction_jobs as jobs, mock_extractor
    from globiq.platform.audit.intents import IntentConflict
    from globiq.platform.identity.membership.services import Denied

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), session_user, current_setting('server_version_num')")
            check(cursor.fetchone() == (database["NAME"], database["USER"], "170011"), "Unverified database")
            role = "globiq_extraction_worker" if phase == "claim" else "globiq_extraction_executor"
            cursor.execute(f"SET ROLE {role}")
            cursor.execute("SELECT current_user")
            check(cursor.fetchone() == (role,), "Unverified effective PostgreSQL role")
        if phase == "claim":
            claimed = jobs.claim()
            check(claimed is not None and claimed.job_id == job_id, "Wrong job claimed")
            emit(event="product", outcome="LEASED", owner=str(claimed.owner), generation=claimed.generation)
        elif phase == "reconcile":
            emit(event="product", outcome=jobs.reconcile(job_id))
        else:
            lease = jobs.Lease(job_id, UUID(lease_in["owner"]), lease_in["generation"])
            if case == "normal":
                jobs.execute(lease)
                emit(event="product", outcome=jobs.reconcile(job_id))
            else:
                verify_denial(jobs, mock_extractor, Denied, IntentConflict, lease, case)
    finally:
        connection.close()


def verify_denial(jobs, producer, denied, conflict, lease, case):
    from django.db import IntegrityError

    try:
        if case in {"missing_rights", "revoked_rights", "foreign_job", "stale_generation", "forged_owner"}:
            jobs.read_input(lease)
        elif case == "audit_failure":
            try:
                jobs.execute(lease)
            except IntegrityError:
                emit(event="product", outcome="DENIED", case=case)
                return
            raise RuntimeError("Mandatory audit failure did not abort the effect")
        elif case in {"wrong_version", "wrong_digest", "provider_result", "wrong_purpose"}:
            source = jobs.read_input(lease)
            candidates = producer.extract(source.data, fixture_id=source.fixture_id, family=source.family,
                                          profile=source.profile)
            if case == "wrong_purpose":
                try:
                    jobs.accept(lease, source, candidates, purpose="UNQUALIFIED")
                except TypeError:
                    emit(event="product", outcome="DENIED", case=case)
                    return
                raise RuntimeError("Untrusted purpose was accepted")
            substitutions = {"wrong_version": {"version_id": uuid4()}, "wrong_digest": {"digest": "0" * 64},
                             "provider_result": {"producer": "unregistered-provider"}}
            jobs.accept(lease, replace(source, **substitutions[case]), candidates)
        else:
            raise RuntimeError("Unsupported product denial case")
    except (denied, conflict):
        emit(event="product", outcome="DENIED", case=case)
    else:
        raise RuntimeError("Protected product operation was unexpectedly authorized")


def isolated_main(mode):
    containment(mode)
    if mode == "control":
        control_collectors()
        return
    marker = probes(control=False)
    emit(event="probes", denied=marker)
    config = json.loads(sys.stdin.readline())
    check(set(config) == {"settings", "database", "port", "phase", "job", "lease", "case", "crash"},
          "Unknown sandbox request metadata")
    check((mode == "dispatch") == (config["phase"] == "claim"), "Role and operation mismatch")
    if mode == "dispatch":
        check(set(config["settings"]) == {"EXTRACTION_WORKER_LEASE_SECONDS"}, "Dispatcher received executor settings")
    if config["crash"]:
        pid = os.fork()
        if pid != 0:
            _, status = os.waitpid(pid, 0)
            check(os.waitstatus_to_exitcode(status) == -9, "Missing SIGKILL checkpoint")
            sys.exit(137)
    with ExitStack() as stack:
        inner_relay(config["port"], stack)
        with socket.create_connection(("127.0.0.1", config["port"]), timeout=2) as probe:
            probe.sendall(b"TEST")
            probe.shutdown(socket.SHUT_WR)
            check(probe.recv(1) == b"", "Relay accepted unrecognized traffic")
        product(config["settings"], config["database"], config["port"], config["phase"],
                UUID(config["job"]), config["lease"], config["case"])
    if config["crash"]:
        check(sys.stdin.readline() == "kill\n", "Crash checkpoint was not reached")
        os.kill(os.getpid(), signal.SIGKILL)


def invoke(cases, assets, seen, attempt, phase, *, lease=None, case="normal", seconds=55, crash=False):
    from django.conf import settings

    dispatch = phase == "claim"
    mode = "dispatch" if dispatch else "executor"
    credentials = cases.database if dispatch else cases.executor_db
    config = {"settings": {"EXTRACTION_WORKER_LEASE_SECONDS": seconds}, "database": credentials,
              "port": credentials["PORT"], "phase": phase, "job": str(attempt), "lease": lease, "case": case,
              "crash": crash}
    if not dispatch:
        config["settings"].update({
            "SECRET_KEY": settings.SECRET_KEY, "CASE_AUTHORITY_KEY": settings.CASE_AUTHORITY_KEY,
            "EXTRACTION_AUTHORITY_KEY": settings.EXTRACTION_AUTHORITY_KEY,
            "EXTRACTION_WORKER_AUTHORITY_KEY": settings.EXTRACTION_WORKER_AUTHORITY_KEY,
            "TENANT_PROOF_KEY": settings.TENANT_PROOF_KEY,
            "CASE_MANIFEST_PATH": "/opt/case_manifest.json", "PRIVATE_STORAGE_ROOT": "/source",
            "DOCUMENT_FIXTURE_ROOT": "/fixtures",
        })
    custody = None if dispatch else (cases.staging, cases.root)
    with namespace(mode, assets, custody=custody) as root, host_relay(cases.cluster, credentials, root):
        with running(mode, root) as process:
            namespace_evidence(process, seen, mode)
            probes_found = receive(process)
            check(probes_found["event"] == "probes" and len(probes_found["denied"]) == 11,
                  "Restricted probes did not execute")
            emit(evidence="EXECUTED_TEST_FIXTURE", mode=mode, **probes_found)
            send(process, json.dumps(config))
            result = receive(process)
            if result["event"] == "isolated_error":
                emit(**result)
            check(result["event"] == "product", "Missing product execution evidence")
            if crash:
                send(process, "kill")
            expected = 137 if crash else 0
            check(process.wait(timeout=12) == expected, "Isolated product process did not exit as expected")
            stderr = process.stderr.read()
            # Report only a generic error when captured diagnostics contain more than the test permits.
            check(not stderr.strip(), "Isolated product diagnostics were not empty")
            emit(event="isolated_product", evidence="EXECUTED_PRODUCT", phase=phase, case=case,
                 outcome=result["outcome"], exit_code=expected, generation=result.get("generation"))
    return result


def isolated_checkpoints(cases, assets):
    """Run new network-qualified cases through the real WP-M5-02 product methods."""
    from time import sleep
    from globiq.capabilities.trade_execution.documents import extraction, services, storage_lifecycle
    from globiq.capabilities.trade_execution.documents.extraction_job_models import ExtractionJob
    from globiq.capabilities.trade_execution.documents.extraction_models import (
        CANDIDATES, SUBMIT, ExtractionAttempt, FieldCandidate,
    )
    from globiq.capabilities.trade_execution.documents.models import DocumentVersion
    from globiq.capabilities.trade_execution.documents.review_models import CorrectionProposal, ReviewEvent
    from globiq.capabilities.trade_execution.documents.staging import FIXTURES
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent, ExtractionExecutionEvidence
    from globiq.platform.decision_qualification.models import RelianceFact
    from django.db import connection

    seen = set()
    with namespace("control", assets) as root, running("control", root) as control:
        seen.update(namespace_evidence(control, seen, "control"))
        evidence = receive(control)
        check(evidence["event"] == "control" and evidence["receipts"] == 12, "Missing local positive control")
        emit(evidence="EXECUTED_TEST_FIXTURE", **evidence)
        tables = set(connection.introspection.table_names())
        reliance = RelianceFact.objects.using("custody").count()
        invoice = cases.storage.managed("IV-01")
        versions = (invoice, cases.storage.managed("IV-02", document=invoice.document_id),
                    cases.storage.managed("PV-01"))
        for index, version in enumerate(versions):
            _, attempt = cases.pending(version=version)
            cases.human(version, CANDIDATES, fields=["quantity"])
            if index == 0:
                crashed = invoke(cases, assets, seen, attempt, "claim", seconds=1, crash=True)
                check(crashed["generation"] == 1, "Invalid first lease")
                sleep(2.1)
            lease = invoke(cases, assets, seen, attempt, "claim")
            check(lease["generation"] == (2 if index == 0 else 1), "Invalid recovered lease")
            check(invoke(cases, assets, seen, attempt, "finish", lease=lease, crash=index == 0)["outcome"]
                  == "COMPLETED", "Isolated result was not committed")
            if index == 0:
                candidate_ids = tuple(FieldCandidate.objects.filter(attempt_id=attempt).values_list("pk", flat=True))
                check(invoke(cases, assets, seen, attempt, "reconcile")["outcome"] == "COMPLETED"
                      and candidate_ids == tuple(FieldCandidate.objects.filter(attempt_id=attempt)
                                                 .values_list("pk", flat=True)), "Lost result was not reconciled")
            evidence = ExtractionExecutionEvidence.objects.using("custody").get(
                pk=ExtractionJob.objects.get(pk=attempt).receipt_id,
            )
            check(evidence.origin_receipt.effect_id == attempt and evidence.generation == lease["generation"]
                  and evidence.audit.actor_id == cases.service.audit_actor_id
                  and evidence.audit.membership_id is None and evidence.audit.operation == "accept_worker_extraction_result",
                  "O18 provenance is inconsistent")
            status = extraction.attempt_status(cases.request, **cases.source.args(version), attempt_id=attempt)
            candidates = extraction.field_candidates(cases.request, **cases.source.args(version), attempt_id=attempt)
            check(status["state"] == "COMPLETED" and [field["field_key"] for field in candidates] == ["quantity"]
                  and "raw_value" not in candidates[0]
                  and FieldCandidate.objects.filter(attempt_id=attempt, version_id=version.pk).count() == 12,
                  "Incorrect candidate disclosure or immutable attribution")
            stored = ExtractionAttempt.objects.get(pk=attempt)
            check(stored.digest == version.digest == FIXTURES[version.fixture_id].digest
                  and stored.version_id == version.pk and status["attempt_id"] == str(attempt),
                  "Unapproved fixture digest or version")
            emit(event="provenance", evidence="EXECUTED_PRODUCT", fixture_id=version.fixture_id,
                 source_sha256=version.digest, candidates=12, projected_fields=["quantity"])

        version, attempt = cases.pending()
        lease = invoke(cases, assets, seen, attempt, "claim")
        for case in ("wrong_version", "wrong_digest", "wrong_purpose", "provider_result", "forged_owner",
                     "stale_generation"):
            offered = dict(lease)
            if case == "forged_owner":
                offered["owner"] = str(uuid4())
            if case == "stale_generation":
                offered["generation"] += 1
            check(invoke(cases, assets, seen, attempt, "finish", lease=offered, case=case)["outcome"] == "DENIED",
                  "Product denial missing")
        with cases.block_insert("identity_auditdecisionrecord"):
            check(invoke(cases, assets, seen, attempt, "finish", lease=lease, case="audit_failure")["outcome"]
                  == "DENIED", "Mandatory audit rollback missing")
        cases.grant(version, attempt, SUBMIT, revoke=True)
        check(invoke(cases, assets, seen, attempt, "finish", lease=lease, case="revoked_rights")["outcome"] == "DENIED",
              "Revoked rights were accepted")
        _, missing = cases.pending(allowed=False)
        no_rights = invoke(cases, assets, seen, missing, "claim")
        check(invoke(cases, assets, seen, missing, "finish", lease=no_rights, case="missing_rights")["outcome"] == "DENIED",
              "Absent rights were accepted")

        cases.source.intake.allow(case=cases.source.foreign, actor="foreign")
        foreign = cases.source.request("foreign")
        upload, _ = storage_lifecycle.begin(foreign, case_id=cases.source.foreign.pk, key=str(uuid4()),
                                            fixture_id="IV-01", family=FIXTURES["IV-01"].family)
        with cases.storage.storage_role():
            storage_lifecycle.seal(foreign, upload_id=upload, key=str(uuid4()))
        services.commit(foreign, upload_id=upload, key=str(uuid4()))
        foreign_version = DocumentVersion.objects.get(intent_id=upload)
        cases.setup_request(foreign_version, "foreign")
        foreign_attempt = UUID(cases.enqueue(foreign_version, request=foreign)["attempt_id"])
        check(invoke(cases, assets, seen, foreign_attempt, "finish", lease=lease,
                     case="foreign_job")["outcome"] == "DENIED", "Foreign tenant was accepted")
        for key in (attempt, missing, foreign_attempt):
            check(not FieldCandidate.objects.filter(attempt_id=key).exists()
                  and ExtractionJob.objects.get(pk=key).receipt_id is None
                  and CommittedIntent.objects.filter(effect_id=key).count() == 1
                  and not AuditDecisionRecord.objects.filter(
                      resource_id=key, operation="accept_worker_extraction_result",
                  ).exists(), "Denied operation left protected state")
        check(tables == set(connection.introspection.table_names())
              and not CorrectionProposal.objects.using("custody").exists()
              and not ReviewEvent.objects.using("custody").exists()
              and RelianceFact.objects.using("custody").count() == reliance,
              "Unexpected human review or reliance effect")
        send(control, "stop")
        final = receive(control)
        check(final == {"event": "collector_cleanup", "forbidden_receipts": 0}
              and control.wait(timeout=5) == 0 and not control.stderr.read().strip(),
              "Collector received forbidden traffic or did not clean up")
        emit(evidence="EXECUTED_TEST_FIXTURE", **final)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode == "socket-probe":
        try:
            tcp_probe(TCP["ipv4"])
        except OSError as exc:
            print(exc.errno)
            sys.exit(3)
    else:
        try:
            isolated_main(mode)
        except Exception as exc:
            emit(event="isolated_error", mode=mode, error=type(exc).__name__,
                 frames=[f"{Path(frame.filename).name}:{frame.lineno}:{frame.name}" for frame in
                         extract_tb(exc.__traceback__)[-8:]])
            sys.exit(1)

"""Privileged, disposable CI setup. The test and product run after privilege drop."""

import ctypes
import os
from pathlib import Path
import re
import resource
import stat
import subprocess
import sys


PYTHON = "/usr/bin/python3.12"
IP = "/usr/sbin/ip"
MOUNT = "/usr/bin/mount"


def command(program, *args):
    subprocess.run([program, *map(str, args)], check=True, env={"PATH": "/usr/sbin:/usr/bin"})


def mount_read_only(source, target):
    command(MOUNT, "--bind", source, target)
    command(MOUNT, "-o", "remount,bind,ro,nosuid,nodev", target)


def prctl(option, value):
    if ctypes.CDLL(None, use_errno=True).prctl(option, value, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "Sandbox privilege setup failed")


def main():
    root_arg, mode, host_net, host_mount = sys.argv[1:]
    root = Path(root_arg)
    uid = int(os.environ["SUDO_UID"])
    gid = int(os.environ["SUDO_GID"])
    if (os.geteuid() != 0 or uid <= 0 or gid <= 0 or root.parent != Path("/tmp")
            or not re.fullmatch(r"globiq-egress-[a-z0-9_]{8}", root.name)
            or root.resolve() != root or root.stat().st_uid != uid or stat.S_IMODE(root.stat().st_mode) != 0o700
            or mode not in {"control", "dispatch", "executor"}):
        raise RuntimeError("Unverified disposable sandbox request")
    if (os.readlink("/proc/self/ns/net") == host_net
            or os.readlink("/proc/self/ns/mnt") == host_mount):
        raise RuntimeError("Sandbox namespace was not created")

    jail = root / "jail"
    for relative in ("usr/lib", "proc", "opt", "transport", "source", "fixtures", "etc"):
        path = jail / relative
        if not stat.S_ISDIR(path.lstat().st_mode) or path.resolve() != path:
            raise RuntimeError("Invalid sandbox mount target")
    command(MOUNT, "--make-rprivate", "/")
    command(IP, "link", "set", "dev", "lo", "up")
    if mode == "control":
        for address in ("198.18.0.1/32", "10.77.54.1/32", "169.254.72.1/32", "fd54:54::1/128"):
            command(IP, "address", "add", address, "dev", "lo")
    mount_read_only("/usr/lib", jail / "usr/lib")
    command(MOUNT, "-t", "proc", "-o", "ro,nosuid,nodev,noexec", "proc", jail / "proc")
    if mode != "control":
        transport = root / "transport"
        if (transport.resolve() != transport or transport.stat().st_uid != uid
                or [path.name for path in transport.iterdir()] != ["pg.sock"]
                or not stat.S_ISSOCK((transport / "pg.sock").lstat().st_mode)):
            raise RuntimeError("Unverified sandbox transport")
        mount_read_only(root / "transport", jail / "transport")
    if mode == "executor":
        for key in ("source", "fixtures"):
            path = (root / key).resolve(strict=True)
            if (not path.is_dir() or path.parent.parent != Path("/tmp") or path.stat().st_uid != uid
                    or path.parent.stat().st_uid != uid
                    or not re.fullmatch(r"wp-m5-01-storage-[a-z0-9_]{8}", path.parent.name)
                    or path.name != {"source": "staging", "fixtures": "fixtures"}[key]):
                raise RuntimeError("Unverified private custody mount")
            mount_read_only(path, jail / key)

    os.chroot(jail)
    os.chdir("/")
    cap_last = int(Path("/proc/sys/kernel/cap_last_cap").read_text())
    for capability in range(cap_last + 1):
        prctl(24, capability)  # PR_CAPBSET_DROP
    prctl(38, 1)  # PR_SET_NO_NEW_PRIVS
    os.setgroups([])
    if mode == "dispatch":
        uid = gid = 65534
    os.setgid(gid)
    os.setuid(uid)
    os.closerange(3, resource.getrlimit(resource.RLIMIT_NOFILE)[0])
    os.execve(PYTHON, [PYTHON, "-B", "/opt/network_boundary.py", mode],
              {"PATH": "/usr/bin", "PYTHONPATH": "/opt/wheels", "GLOBIQ_ENV": "ci-synthetic"})


if __name__ == "__main__":
    main()

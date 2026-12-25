"""Record the execution environment (Python, platform, hardware, package versions)."""
from __future__ import annotations

import importlib.metadata as md
import os
import platform
import sys
from datetime import datetime, timezone

PACKAGES = ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "jsonschema", "referencing",
            "pytest", "nbformat", "nbclient", "ipykernel")


def environment_record() -> dict:
    versions = {}
    for name in PACKAGES:
        try:
            versions[name] = md.version(name)
        except md.PackageNotFoundError:
            versions[name] = None
    return {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.replace("\n", " "),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "packages": versions,
        "models_downloaded": [],
        "network_used": False,
    }

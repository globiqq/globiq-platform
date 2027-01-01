"""Operator steps for the change to email sign-in. Prints user numbers and states, never an address."""
from collections import Counter
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from ...attempts import purge_expired
from ...email_accounts import EmailUnavailable, classify, enroll


def _resolutions(pairs):
    result = {}
    for key, address in pairs:
        if not key.isascii() or not key.isdecimal() or key.startswith("0") or not isinstance(address, str):
            raise ValueError
        user_id = int(key)
        if user_id in result or user_id > 2**31 - 1:
            raise ValueError
        result[user_id] = address
    return result


class Command(BaseCommand):
    help = "Report the accounts that cannot sign in by email yet, enroll verified ones, or purge old attempts."

    def add_arguments(self, parser):
        parser.add_argument("step", choices=("report", "enroll", "purge-attempts"))
        parser.add_argument("--file", type=Path, help='enroll: JSON object {"<user id>": "<verified address>"}')

    def handle(self, *, step, file, **options):
        if step == "purge-attempts":
            self.stdout.write(json.dumps({"purged": purge_expired()}))
            return
        if step == "enroll":
            if file is None:
                raise CommandError("enroll needs --file")
            try:
                resolutions = json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=_resolutions)
                if not isinstance(resolutions, dict) or not resolutions:
                    raise ValueError
                self.stdout.write(json.dumps({"enrolled": enroll(resolutions)}))
            except (ValueError, TypeError, EmailUnavailable):
                raise CommandError("Nothing was enrolled: an entry is unknown, invalid, taken or still shared") from None
        states = classify()
        self.stdout.write(json.dumps({"counts": Counter(states.values()),
                                      "held": {k: v for k, v in states.items() if v != "ENROLLED"}}))

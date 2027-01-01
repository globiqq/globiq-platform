"""The canonical email key of IC-EP01-SESSION v3.1.0."""
import re

EMAIL = re.compile(
    r"^(?=[^@]{1,64}@)[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+(?![\s\S])"
)


def email_key(value):
    """The whole address in ASCII lower case, or None when it is not one valid address.

    Nothing is trimmed, and dots and plus tags are kept: they name different accounts.
    """
    if not isinstance(value, str) or not 5 <= len(value) <= 254 or EMAIL.match(value) is None:
        return None
    return value.lower()

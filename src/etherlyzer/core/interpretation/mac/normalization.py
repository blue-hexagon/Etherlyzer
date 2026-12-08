from etherlyzer.core.interpretation.mac.constants import HEX_DIGITS, VALID_SEPARATORS


def normalize(mac: str) -> str:
    mac = mac.strip()
    mac = "".join(c for c in mac.lower() if c in HEX_DIGITS)
    return mac


def normalize_except(mac: str, _except: str | None = None) -> str:
    if _except is not None and len(_except) != 1:
        raise ValueError("Except char must be exactly 1 character!")

    mac = mac.strip()
    mac = "".join(c for c in mac.lower() if c in {HEX_DIGITS, _except})
    return mac


def normalize_strict(mac: str) -> str:
    normalized = normalize(mac)

    if len(normalized) != 12:
        raise ValueError(f"Invalid MAC address: {mac!r}")
    if any(c.lower() not in HEX_DIGITS and c not in VALID_SEPARATORS for c in mac):
        raise ValueError(f"Invalid MAC address: {mac!r}")

    return normalized

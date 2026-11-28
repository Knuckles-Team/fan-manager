"""Build the ``inventory-probe-management/v1`` payload from recorded-shape ``ipmitool`` output.

Pure functions: each takes the text of one existing read and returns one fact. A fact the
controller does not report is ``None``; nothing is guessed.
"""

from __future__ import annotations

import json
import re
from typing import Any

SCHEMA = "inventory-probe-management/v1"
_MAC = re.compile(r"^[0-9a-fA-F]{2}([:-][0-9a-fA-F]{2}){5}$")
_CRITICAL = {"cr", "nr"}


def unreachable() -> dict[str, Any]:
    return {"schema": SCHEMA, "reachable": False}


def _fields(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in (text or "").splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip() and key.strip() not in found:
            found[key.strip()] = value.strip()
    return found


def controller_model(mc_info: str) -> str | None:
    name = _fields(mc_info).get("Product Name", "")
    return None if not name or name.lower().startswith("unknown") else name


def firmware_version(mc_info: str) -> str | None:
    return _fields(mc_info).get("Firmware Revision") or None


def controller_mac(lan_print: str) -> str | None:
    mac = _fields(lan_print).get("MAC Address", "")
    return mac.lower().replace("-", ":") if _MAC.match(mac) else None


def controller_address(lan_print: str) -> str | None:
    address = _fields(lan_print).get("IP Address", "")
    return address if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", address) else None


def power_state(status: str) -> str:
    match = re.search(r"Chassis Power is (on|off)\b", status or "")
    return match.group(1) if match else "unknown"


def thermal_critical(sensor_list: str) -> bool:
    """True when any sensor reports a critical (``cr``) or non-recoverable (``nr``) status."""
    for line in (sensor_list or "").splitlines():
        parts = [part.strip() for part in line.split("|")]
        if len(parts) > 3 and parts[3].lower() in _CRITICAL:
            return True
    return False


def split_credential(resolved: str) -> tuple[str, str]:
    """The target user and password of a resolved credential.

    A JSON object with ``user`` and ``password`` carries both; any other value is the password of
    the default ``root`` user.
    """
    try:
        document = json.loads(resolved)
    except ValueError:
        return "root", resolved
    if isinstance(document, dict) and isinstance(document.get("password"), str):
        return str(document.get("user") or "root"), document["password"]
    return "root", resolved


def build(
    *,
    mc_info: str,
    lan_print: str,
    power_status: str,
    sensor_list: str,
    host: str | None,
) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "reachable": True,
        "controller": {
            "id": controller_mac(lan_print),
            "address": controller_address(lan_print) or host,
            "firmware_version": firmware_version(mc_info),
            "model": controller_model(mc_info),
        },
        "power": power_state(power_status),
        "thermal_critical": thermal_critical(sensor_list),
    }

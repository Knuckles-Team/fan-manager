"""CONN-FAN-MANAGER-R006.2: the controller inventory tool returns the management probe.

The runner replays ``ipmitool`` output recorded from a real controller (``tests/fixtures/ipmitool``;
the controller address and MAC replaced by documentation values).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

import pytest
from fastmcp import Client
from pydantic import BaseModel, ConfigDict
from scion_sdk.connector import build_server

from fan_manager import ipmi, ipmi_inventory
from fan_manager.ipmi_api import IpmiApi

FIXTURES = Path(__file__).parent / "fixtures" / "ipmitool"
SECRET = "bmc-password-value"


class _Controller(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str | None
    address: str | None
    firmware_version: str | None
    model: str | None


class _Probe(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_: Literal["inventory-probe-management/v1"]
    reachable: Literal[True]
    controller: _Controller
    power: Literal["on", "off", "unknown"]
    thermal_critical: bool


def _validate(payload: dict[str, Any]) -> _Probe:
    body = dict(payload)
    body["schema_"] = body.pop("schema")
    return _Probe.model_validate(body)


class ReplayRunner:
    """Replays recorded output by ipmitool subcommand; records argv, never touches a controller."""

    def __init__(self, fail: str | None = None, sensors: str | None = None) -> None:
        self.argvs: list[list[str]] = []
        self.fail = fail
        self.sensors = sensors

    def which(self, name: str) -> str:
        return f"/usr/bin/{name}"

    def run(self, argv: list[str], *, check: bool = True) -> str:
        self.argvs.append(argv)
        tail = argv[-3:]
        if self.fail and self.fail in " ".join(argv):
            raise RuntimeError("unreachable")
        if tail[-2:] == ["mc", "info"]:
            return (FIXTURES / "mc_info.txt").read_text()
        if tail[-2:] == ["lan", "print"]:
            return (FIXTURES / "lan_print.txt").read_text()
        if tail == ["chassis", "power", "status"]:
            return (FIXTURES / "power_status.txt").read_text()
        if tail[-2:] == ["sensor", "list"]:
            return self.sensors or (FIXTURES / "sensor_list.txt").read_text()
        raise AssertionError(f"unexpected ipmitool call {argv}")


@pytest.fixture
def runner(monkeypatch: pytest.MonkeyPatch) -> ReplayRunner:
    replay = ReplayRunner()
    monkeypatch.setattr(ipmi, "_DEFAULT_RUNNER", replay)
    monkeypatch.setenv("FAN_TEST_BMC_SECRET", SECRET)
    return replay


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_inventory_payload_matches_the_probe_schema(runner: ReplayRunner) -> None:
    payload = IpmiApi().inventory(host="bmc.example.com", credential_ref="env:FAN_TEST_BMC_SECRET")
    probe = _validate(payload)
    assert probe.controller.id == "aa:bb:cc:00:00:01"
    assert probe.controller.address == "192.0.2.10"
    assert probe.controller.firmware_version == "1.98"
    assert probe.controller.model is None  # the controller reports "Unknown (0x100)"
    assert probe.power == "on"
    assert probe.thermal_critical is False
    assert [argv[-2:] for argv in runner.argvs] == [
        ["mc", "info"],
        ["lan", "print"],
        ["power", "status"],
        ["sensor", "list"],
    ]


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
@pytest.mark.parametrize("status", ["cr", "nr"])
def test_a_critical_sensor_sets_thermal_critical(
    monkeypatch: pytest.MonkeyPatch, status: str
) -> None:
    rows = (FIXTURES / "sensor_list.txt").read_text().splitlines()
    index = next(i for i, row in enumerate(rows) if row.startswith("Ambient Temp"))
    cells = rows[index].split("|")
    cells[3] = f" {status}    "
    rows[index] = "|".join(cells)
    monkeypatch.setattr(ipmi, "_DEFAULT_RUNNER", ReplayRunner(sensors="\n".join(rows)))
    assert IpmiApi().inventory()["thermal_critical"] is True


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_unreachable_controller_returns_reachable_false(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ipmi, "_DEFAULT_RUNNER", ReplayRunner(fail="mc info"))
    assert IpmiApi().inventory(host="bmc.example.com") == {
        "schema": "inventory-probe-management/v1",
        "reachable": False,
    }


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_credentials_never_appear_in_the_payload(runner: ReplayRunner) -> None:
    ref = "env:FAN_TEST_BMC_SECRET"
    payload = IpmiApi().inventory(host="bmc.example.com", credential_ref=ref)
    assert any(SECRET in argv for argv in runner.argvs)  # the secret reached ipmitool only
    text = json.dumps(payload)
    assert SECRET not in text and ref not in text


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_credential_may_carry_the_user_and_the_password() -> None:
    assert ipmi_inventory.split_credential('{"user": "admin", "password": "p"}') == ("admin", "p")
    assert ipmi_inventory.split_credential("plain") == ("root", "plain")


def _server() -> Any:
    return build_server("fan_manager", command_args=[])[1]


@pytest.mark.spec("CONN-FAN-MANAGER-R006.3")
async def test_served_tool_set_lists_the_inventory_tool() -> None:
    async with Client(_server()) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
    tool = tools["fan_manager_ipmi_inventory"]
    assert tool.annotations.read_only_hint is True
    assert set(tool.input_schema["properties"]) == {"host", "credential_ref"}


@pytest.mark.spec("CONN-FAN-MANAGER-R006.4")
@pytest.mark.spec("CONN-FAN-MANAGER-R006")
async def test_served_inventory_tool_returns_the_probe_schema(runner: ReplayRunner) -> None:
    async with Client(_server()) as client:
        result = await client.call_tool(
            "fan_manager_ipmi_inventory",
            {"host": "bmc.example.com", "credential_ref": "env:FAN_TEST_BMC_SECRET"},
        )
    data = result.structured_content
    probe = _validate(data.get("data", data) if isinstance(data, dict) else data)
    assert probe.controller.id == "aa:bb:cc:00:00:01"
    assert SECRET not in json.dumps(data)

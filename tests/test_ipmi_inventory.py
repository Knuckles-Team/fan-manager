"""The controller inventory tool, against recorded ipmitool output (CONN-FAN-MANAGER-R006)."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Literal

import pytest
from pydantic import BaseModel, ConfigDict

sys.argv = ["fan-manager"]

from scion_sdk.connector import build_server  # noqa: E402

from fan_manager import ipmi  # noqa: E402
from fan_manager.ipmi_api import INVENTORY_SCHEMA, IpmiApi  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures"
SECRET = "bmc-fixture-password-0123"  # sanitizer:ignore - synthetic test fixture
TOOL = "fan_manager_ipmi_inventory"


class _Controller(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str | None
    address: str | None
    firmware_version: str | None
    model: str | None


class _Probe(BaseModel):
    """The ``inventory-probe-management/v1`` object, as the arbora consumer reads it."""

    model_config = ConfigDict(extra="forbid")

    schema_: Literal["inventory-probe-management/v1"]
    reachable: bool
    controller: _Controller | None = None
    power: Literal["on", "off", "unknown"] | None = None
    thermal_critical: bool | None = None


def _validate(payload: dict[str, Any]) -> _Probe:
    body = dict(payload)
    body["schema_"] = body.pop("schema")
    return _Probe.model_validate(body)


class _RecordedRunner:
    """Replays recorded ipmitool output keyed by the subcommand."""

    def __init__(self, sensors: str = "ipmitool_sensor_list.txt", fail: bool = False):
        self.sensors = sensors
        self.fail = fail
        self.argvs: list[list[str]] = []

    def which(self, name: str) -> str:
        return f"/usr/bin/{name}"

    def run(self, argv: list[str], *, check: bool = True) -> str:
        self.argvs.append(argv)
        if self.fail:
            raise RuntimeError("no route to host")
        tail = " ".join(
            argv[argv.index("lanplus") + 7 :] if "lanplus" in argv else argv[1:]
        )
        name = {
            "mc info": "ipmitool_mc_info.txt",
            "lan print 1": "ipmitool_lan_print.txt",
            "chassis power status": "ipmitool_power_status.txt",
            "sensor list": self.sensors,
        }[tail]
        return (FIXTURES / name).read_text()


@pytest.fixture
def credential(monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setenv(
        "FAN_TEST_BMC_LOGIN", json.dumps({"user": "admin", "password": SECRET})
    )
    return "env://FAN_TEST_BMC_LOGIN"


def _use(monkeypatch: pytest.MonkeyPatch, runner: _RecordedRunner) -> _RecordedRunner:
    monkeypatch.setattr(ipmi, "_DEFAULT_RUNNER", runner)
    return runner


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_inventory_payload_matches_the_probe_schema(
    monkeypatch: pytest.MonkeyPatch, credential: str
) -> None:
    _use(monkeypatch, _RecordedRunner())
    payload = IpmiApi().inventory(host="192.0.2.40", credential_ref=credential)
    probe = _validate(payload)
    assert payload["schema"] == INVENTORY_SCHEMA
    assert probe.reachable is True
    assert payload["controller"] == {
        "id": "18:66:da:ab:cd:ef",
        "address": "192.0.2.40",
        "firmware_version": "2.83",
        "model": None,
    }
    assert payload["power"] == "on"
    assert payload["thermal_critical"] is False


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_critical_sensor_sets_thermal_critical(
    monkeypatch: pytest.MonkeyPatch, credential: str
) -> None:
    _use(monkeypatch, _RecordedRunner(sensors="ipmitool_sensor_list_critical.txt"))
    payload = IpmiApi().inventory(host="192.0.2.40", credential_ref=credential)
    assert payload["thermal_critical"] is True


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_unreachable_controller_returns_reachable_false(
    monkeypatch: pytest.MonkeyPatch, credential: str
) -> None:
    _use(monkeypatch, _RecordedRunner(fail=True))
    payload = IpmiApi().inventory(host="192.0.2.40", credential_ref=credential)
    assert payload == {"schema": INVENTORY_SCHEMA, "reachable": False}
    assert _validate(payload).reachable is False
    assert IpmiApi().inventory(host="192.0.2.40", credential_ref="env://UNSET_X_Y") == {
        "schema": INVENTORY_SCHEMA,
        "reachable": False,
    }


@pytest.mark.spec("CONN-FAN-MANAGER-R006.2")
def test_credentials_never_appear_in_the_payload(
    monkeypatch: pytest.MonkeyPatch, credential: str
) -> None:
    runner = _use(monkeypatch, _RecordedRunner())
    payload = IpmiApi().inventory(host="192.0.2.40", credential_ref=credential)
    rendered = json.dumps(payload)
    assert SECRET not in rendered
    assert credential not in rendered
    assert any(SECRET in argv for argv in runner.argvs)  # used for login only


def _served(monkeypatch: pytest.MonkeyPatch, credential: str):
    from fastmcp import Client

    _use(monkeypatch, _RecordedRunner())
    mcp = build_server("fan_manager", command_args=[])[1]

    async def run() -> tuple[Any, Any]:
        async with Client(mcp) as client:
            tools = {t.name: t for t in await client.list_tools()}
            result = await client.call_tool(
                TOOL, {"host": "192.0.2.40", "credential_ref": credential}
            )
            return tools, result

    return asyncio.run(run())


@pytest.mark.spec("CONN-FAN-MANAGER-R006.3")
def test_served_tool_set_lists_the_inventory_tool(
    monkeypatch: pytest.MonkeyPatch, credential: str
) -> None:
    tools, _ = _served(monkeypatch, credential)
    assert TOOL in tools
    assert len(tools) == 36
    assert tools[TOOL].annotations.readOnlyHint is True


@pytest.mark.spec("CONN-FAN-MANAGER-R006")
@pytest.mark.spec("CONN-FAN-MANAGER-R006.4")
def test_served_inventory_tool_returns_the_probe_schema(
    monkeypatch: pytest.MonkeyPatch, credential: str
) -> None:
    _, result = _served(monkeypatch, credential)
    payload = result.structured_content
    if "result" in payload and "schema" not in payload:
        payload = payload["result"]
    probe = _validate(payload)
    assert probe.reachable is True
    assert probe.controller is not None
    assert probe.controller.id == "18:66:da:ab:cd:ef"
    assert SECRET not in json.dumps(payload)

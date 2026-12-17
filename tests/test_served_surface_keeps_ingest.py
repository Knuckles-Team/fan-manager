"""The served surface keeps the telemetry ingest operations as their own tools.

The telemetry ingest operations (temperature, sensors) are two typed tools,
``fan_ingest_telemetry_temperature`` and ``fan_ingest_telemetry_sensors``. ``run_service`` is intentionally not a tool (the endless daemon
loop runs as the CLI service).
"""

import sys
from importlib import metadata

import pytest

sys.argv = ["fan-manager"]

from scion_sdk.connector import build_server
from scion_sdk.mcp.tool_surface import registered_tools


@pytest.mark.spec("CONN-FAN-MANAGER-R001.1")
def test_ingest_telemetry_actions_are_served_as_tools():
    mcp = build_server("fan_manager", command_args=[])[1]
    names = set(registered_tools(mcp))
    assert {"fan_ingest_telemetry_temperature", "fan_ingest_telemetry_sensors"} <= names


@pytest.mark.spec("CONN-FAN-MANAGER-R001.2")
def test_run_service_is_not_a_tool():
    mcp = build_server("fan_manager", command_args=[])[1]
    assert not [n for n in registered_tools(mcp) if "run_service" in n]


@pytest.mark.spec("CONN-FAN-MANAGER-R001.3")
def test_sdk_floor_is_declared_for_the_split_surface():
    import tomllib
    from pathlib import Path

    project = tomllib.loads(
        (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text()
    )["project"]
    from packaging.requirements import Requirement
    from packaging.version import Version

    requirement = Requirement(
        next(d for d in project["dependencies"] if d.startswith("scion-sdk[mcp]"))
    )
    floor = max(Version(s.version) for s in requirement.specifier if s.operator == ">=")
    assert floor >= Version("0.17.1")
    assert requirement.specifier.contains(metadata.version("scion-sdk"))


@pytest.mark.spec("CONN-FAN-MANAGER-R001.4")
@pytest.mark.spec("CONN-FAN-MANAGER-R001.5")
def test_client_lists_ingest_tools_through_the_real_server():
    import asyncio

    from fastmcp import Client

    mcp = build_server("fan_manager", command_args=[])[1]

    async def listed() -> set[str]:
        async with Client(mcp) as client:
            return {tool.name for tool in await client.list_tools()}

    names = asyncio.run(listed())
    assert {"fan_ingest_telemetry_temperature", "fan_ingest_telemetry_sensors"} <= names
    assert len(names) == 36

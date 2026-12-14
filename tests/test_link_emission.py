"""A managed host joins the workload-inventory link by host name (CONN-FAN-MANAGER-R008)."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace
from typing import Any

import pytest
from scion_sdk.links import get_contract, normalize_key

from fan_manager.kg_ingest import ingest_host_link

CONTRACT = "workload-inventory-link"


class _Ingest:
    def __init__(self) -> None:
        self.change_sets: list[Any] = []

    async def submit(self, binding: Any, change_set: Any) -> Any:
        self.change_sets.append(change_set)
        return SimpleNamespace(
            affected_count=len(change_set.entities),
            relationship_count=len(change_set.relationships),
        )


@pytest.mark.spec("CONN-FAN-MANAGER-R008")
def test_a_managed_host_mints_the_shared_host_key_through_the_contract() -> None:
    contract = get_contract(CONTRACT)
    assert normalize_key(contract, "BMC1.Example.test.") == "host:bmc1.example.test"
    ingest = _Ingest()
    result = asyncio.run(ingest_host_link("BMC1.Example.test.", ingest=ingest))
    assert result == {"nodes": 1, "edges": 1, "link_refusals": 0}
    (change_set,) = ingest.change_sets
    node_id = f"linkkey:{CONTRACT}:host:bmc1.example.test"
    (key,) = change_set.entities
    assert (key.id, key.node_type) == (node_id, "LinkKey")
    assert key.properties == {"contract": CONTRACT, "key": "host:bmc1.example.test"}
    (edge,) = change_set.relationships
    assert (edge.source, edge.target, edge.relationship) == (
        "fan:host:BMC1.Example.test.",
        node_id,
        "hasLinkKey",
    )
    replay = _Ingest()
    asyncio.run(ingest_host_link("BMC1.Example.test.", ingest=replay))
    assert replay.change_sets[0].entities[0].id == node_id


@pytest.mark.spec("CONN-FAN-MANAGER-R008")
def test_an_unusable_host_is_refused_for_that_edge_and_no_host_writes_nothing() -> None:
    ingest = _Ingest()
    assert asyncio.run(ingest_host_link("not a host", ingest=ingest)) == {
        "nodes": 0,
        "edges": 0,
        "link_refusals": 1,
    }
    assert asyncio.run(ingest_host_link(None, ingest=ingest)) == {
        "nodes": 0,
        "edges": 0,
        "link_refusals": 0,
    }
    assert ingest.change_sets == []


@pytest.mark.spec("CONN-FAN-MANAGER-R008")
def test_the_served_declaration_reads_back() -> None:
    """``connector://resources`` serves the declaration and it parses again."""
    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    async def read() -> str:
        server = build_server(
            "fan_manager", command_args=["--transport", "stdio", "--auth-type", "none"]
        )[1]
        async with Client(server) as client:
            return (await client.read_resource("connector://resources"))[0].text

    declaration = IngestSourceDeclaration.model_validate(
        json.loads(asyncio.run(read()))
    )
    assert declaration.source("fan-sensors") is not None

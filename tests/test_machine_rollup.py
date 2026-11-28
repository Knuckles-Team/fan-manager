"""CONN-FAN-MANAGER-R006.1: the managed host rolls up to the machine class and observes its key."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from scion_sdk.ingest import KnowledgeIngest

from fan_manager import connector_sources
from fan_manager.kg_ingest import ingest_temperature_readings

rdflib = pytest.importorskip("rdflib")
CORE = "https://knuckles-team.github.io/ontology/core#"
PACK = "https://knuckles-team.github.io/ontology/connector/fan-control#"
TURTLE = Path(__file__).resolve().parents[1] / "fan_manager" / "ontology" / "fan.ttl"
ANCHOR = "urn:machine-key:host:"


class _Transport:
    def __init__(self) -> None:
        self.requests: list[Any] = []

    async def source_status(self, connector, stream):
        return SimpleNamespace(connector=connector, stream=stream, accepted_checkpoint=None)

    async def submit(self, request):
        self.requests.append(request)
        return SimpleNamespace(
            affected_count=len(request.records), relationship_count=len(request.relationships)
        )

    async def store_blob(self, data):
        raise AssertionError("no media")


@pytest.mark.spec("CONN-FAN-MANAGER-R006.1")
async def test_managed_host_rolls_up_and_ingest_observes_the_host_key() -> None:
    graph = rdflib.Graph()
    graph.parse(TURTLE)
    parents = lambda name: set(graph.objects(rdflib.URIRef(PACK + name), rdflib.RDFS.subClassOf))  # noqa: E731
    assert parents("ManagedHost") == {rdflib.URIRef(CORE + "Machine")}
    assert parents("FanController") == {rdflib.URIRef(CORE + "ManagementController")}
    assert connector_sources.SCHEMA_MAPPINGS["ManagedHost"]["ontology_class"] == "Machine"
    host = next(r for r in connector_sources.RESOURCES if r["name"] == "ManagedHost")
    assert [relation["name"] for relation in host["relations"]] == ["observes"]
    assert host["relations"][0]["target"] == "MachineKey"

    transport = _Transport()
    await ingest_temperature_readings(
        [{"response": 61.0, "command": "ipmitool", "status": 200}],
        host="bmc.example.com",
        ingest=KnowledgeIngest(transport, loop=None),
    )
    (request,) = transport.requests
    links = [r for r in request.relationships if r.relation_reference.endswith("/observes")]
    assert len(links) == 1
    assert links[0].source.record_id == "fan:host:bmc.example.com"
    assert links[0].target.record_id.startswith(ANCHOR)
    assert links[0].relation_reference == "connector:fan-manager-mcp#relations/ManagedHost/observes"


@pytest.mark.spec("CONN-FAN-MANAGER-R006.1")
async def test_a_local_host_or_refused_key_writes_the_record_without_the_link() -> None:
    transport = _Transport()
    service = KnowledgeIngest(transport, loop=None)
    reading = [{"response": 61.0, "command": "ipmitool", "status": 200}]
    await ingest_temperature_readings(reading, host=None, ingest=service)
    await ingest_temperature_readings(reading, host="unknown", ingest=service)
    for request in transport.requests:
        assert request.records
        assert not [r for r in request.relationships if r.relation_reference.endswith("/observes")]

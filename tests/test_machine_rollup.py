"""CONN-FAN-MANAGER-R006.1: the managed host rolls up to the machine class.

The pack's :ManagedHost rolls up to ``core:Machine`` and its :FanController
to ``core:ManagementController``; the resource declares the ``observes``
relation and the ingest links a host record to the engine-owned machine-key
anchor of its BMC address. The pack never imports the core ontology.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import rdflib
from medulla import engine as _real_engine
from rdflib import URIRef
from rdflib.namespace import OWL, RDFS
from scion_sdk.ingest import AcceptedContract, KnowledgeIngest
from scion_sdk.machine import OBSERVES_RELATION
from scion_sdk.manifest.sources import ResourceSpec

from fan_manager.connector_sources import RESOURCES, SCHEMA_MAPPINGS
from fan_manager.kg_ingest import (
    CONTRACT,
    ingest_temperature_readings,
)

pytestmark = pytest.mark.spec("CONN-FAN-MANAGER-R006.1")

ONTOLOGY = Path(__file__).resolve().parents[1] / "fan_manager" / "ontology" / "fan.ttl"

CORE = "https://knuckles-team.github.io/ontology/core#"
PACK = "https://knuckles-team.github.io/ontology/connector/fan-control#"

#: An RFC-2606 host stands in for the BMC address of the ingested host.
BMC_HOST = "bmc-01.example"

_READINGS = [{"celsius": 63.0, "status": 200}]


# --- the engine anchor contract, pinned like the SDK's own test does ---------


def _reference_ref(kind: str, raw: str) -> str:
    """The engine function's contract, for a wheel that does not export it yet."""
    value = raw.strip()
    if not value:
        raise ValueError(f"{kind}:empty")
    # A host name has no placeholder list (MEDULLA-MACHINE-R002.1): only labels
    # of a-z0-9- are accepted, anything else is malformed.
    if not all(
        label and all(c.isalnum() and c.isascii() or c == "-" for c in label)
        for label in value.lower().rstrip(".").split(".")
    ):
        raise ValueError(f"{kind}:malformed")
    digest = hashlib.sha256(f"{kind}\n{value}".encode()).hexdigest()[:32]
    return json.dumps(
        {"iri": f"urn:machine-key:{kind}:{digest}", "key": f"{kind}:{value}"}
    )


@pytest.fixture(autouse=True)
def _engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """The anchor derivation lives in the engine wheel; pin its contract when absent."""
    if not hasattr(_real_engine, "machine_key_ref"):
        monkeypatch.setattr(
            _real_engine, "machine_key_ref", _reference_ref, raising=False
        )


# --- the governed ingest transport, the same fake the ingest tests use -------


class _FakeTransport:
    def __init__(self) -> None:
        self.requests: list[Any] = []

    async def accepted_contract(self, _connector: str) -> AcceptedContract:
        return AcceptedContract(CONTRACT.digest)

    async def source_status(self, connector, stream):
        return SimpleNamespace(
            connector=connector, stream=stream, accepted_checkpoint=None
        )

    async def submit(self, request):
        self.requests.append(request)
        return SimpleNamespace(
            affected_count=len(request.records),
            relationship_count=len(request.relationships),
        )

    async def store_blob(self, data):
        raise AssertionError("fan-manager ingestion carries no media")


@pytest.fixture
def ingest():
    transport = _FakeTransport()
    return KnowledgeIngest(transport, loop=None), transport


def _rel_name(relationship: Any) -> str:
    """A ``SourceRelationship``'s kind is the last segment of its reference."""
    return relationship.relation_reference.rsplit("/", 1)[-1]


async def test_managed_host_rolls_up_and_ingest_observes_the_host_key(
    ingest,
) -> None:
    service, transport = ingest

    # 1. The pack rolls the classes up to the medulla core classes ...
    graph = rdflib.Graph()
    graph.parse(ONTOLOGY)
    assert URIRef(CORE + "Machine") in set(
        graph.objects(URIRef(PACK + "ManagedHost"), RDFS.subClassOf)
    )
    assert URIRef(CORE + "ManagementController") in set(
        graph.objects(URIRef(PACK + "FanController"), RDFS.subClassOf)
    )
    # ... and the pack never imports the core ontology.
    assert len(list(graph.objects(None, OWL.imports))) == 0

    # 2. The mapping and the resource declaration carry the roll-up.
    assert SCHEMA_MAPPINGS["ManagedHost"]["ontology_class"] == "Machine"
    managed = next(entry for entry in RESOURCES if entry["name"] == "ManagedHost")
    assert OBSERVES_RELATION in managed["relations"]
    spec = ResourceSpec.model_validate(managed)
    assert {("observes", "MachineKey")} >= {
        (relation.name, relation.target) for relation in spec.relations
    }

    # 3. The ingest links the host record to the engine-owned key anchor of
    # its BMC address; the anchor id follows the machine-observer contract.
    result = await ingest_temperature_readings(_READINGS, host=BMC_HOST, ingest=service)
    assert result["nodes"] > 0
    request = transport.requests[-1]
    observes = [
        relation
        for relation in request.relationships
        if _rel_name(relation) == "observes"
    ]
    assert len(observes) == 1
    assert observes[0].source.record_id == f"fan:host:{BMC_HOST}"
    expected_anchor = (
        "urn:machine-key:host:"
        + hashlib.sha256(f"host\n{BMC_HOST}".encode()).hexdigest()[:32]
    )
    assert observes[0].target.record_id == expected_anchor

    # 4. A refused key (malformed host name) skips the link; the records are
    # still written. The engine refuses `bad_name` as malformed; a host name has
    # no placeholder, so a bare name such as `unknown` is a valid key.
    result = await ingest_temperature_readings(
        _READINGS, host="bad_name", ingest=service
    )
    assert result["nodes"] > 0
    request = transport.requests[-1]
    assert not [
        relation
        for relation in request.relationships
        if _rel_name(relation) == "observes"
    ]
    assert len(request.records) >= 3

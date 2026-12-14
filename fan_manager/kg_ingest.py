"""Native medulla ingestion for Fan Manager thermal telemetry (typed nodes).

CONCEPT:AU-KG.ingest.enterprise-source-extractor. Fan Manager pushes its thermal
timeseries into the ONE medulla knowledge graph as **typed OWL nodes**
— ``:TemperatureReading`` / ``:FanSpeedSetting`` / ``:SensorReading`` samples, each linked
to the ``:ManagedHost`` and its ``:FanController`` — through
``scion_sdk.ingest`` -- the generated ``SourceIngest`` client, not a local
ingestion helper. Node ids follow ``fan:<class>:<extId>`` and each entity's
``node_type`` matches a class the ``fan_manager.ontology`` ``fan.ttl`` federates.
"""

from __future__ import annotations

import hashlib
import logging
import time
from pathlib import Path
from typing import Any

from scion_sdk.ingest import (
    ContractSource,
    KnowledgeIngest,
    SourceStream,
)
from scion_sdk.links import (
    HAS_LINK_KEY,
    LINK_KEY_NODE_TYPE,
    LinkContractError,
    declaration_problem,
    get_contract,
    key_node_id,
    normalize_key,
)
from scion_sdk.machine import MachineKeyRefused, observes_machine

logger = logging.getLogger("fan_manager.kg")

#: The local declaration the engine must have accepted: the connector's mappings.
_DECLARATION = Path(__file__).parent / "ontology" / "mappings" / "source.yaml"

#: The contract every binding of this connector runs under; its digest is the
#: SHA-256 of the shipped mapping declaration, so a changed declaration is
#: refused (``contract_not_accepted``) until the engine accepts the new one.
CONTRACT = ContractSource(digest=hashlib.sha256(_DECLARATION.read_bytes()).hexdigest())

STREAM = SourceStream.for_package(__package__.split(".")[0], "fan", CONTRACT)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# --------------------------------------------------------------------------- #
# Domain mappers — fan-manager records -> typed :Class nodes                   #
# --------------------------------------------------------------------------- #


def _host_id(host: str | None) -> str:
    return f"fan:host:{host or 'localhost'}"


def _controller_id(host: str | None) -> str:
    return f"fan:controller:{host or 'localhost'}"


def _host_and_controller(
    host: str | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Build the shared :ManagedHost + :FanController scaffold nodes/links."""
    hid = _host_id(host)
    cid = _controller_id(host)
    label = host or "localhost"
    entities: list[dict[str, Any]] = [
        {
            "id": hid,
            "node_type": "ManagedHost",
            "name": label,
            "externalToolId": label,
        },
        {
            "id": cid,
            "node_type": "FanController",
            "name": f"BMC:{label}",
            "bmcHost": host,
            "externalToolId": label,
        },
    ]
    rels: list[dict[str, Any]] = [
        {"source": cid, "target": hid, "relationship": "controlsHost"}
    ]
    # The ingested host's BMC address is a machine key: the host record links
    # to the engine-owned machine-key anchor (kind "host"). A refused key
    # (malformed, placeholder, empty) skips the link; the records are still
    # written. The anchor derivation lives in the engine wheel; a wheel that
    # does not export it yet leaves the link unbuilt rather than failing the
    # ingest.
    if host:
        try:
            link = observes_machine(hid, "host", host)
        except (MachineKeyRefused, AttributeError):
            pass
        else:
            rels.append(
                {
                    "source": link.source,
                    "target": link.target,
                    "relationship": "observes",
                }
            )
    return entities, rels


#: The link contract a managed host takes part in, as a peer.
LINK_CONTRACT = "workload-inventory-link"


async def ingest_host_link(
    host: str | None,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write the shared host key of the managed host and its ``hasLinkKey`` edge.

    The key is the contract's own normalization of the BMC host name. A host
    that is no usable key (a placeholder, a non-network host) is refused for
    this edge alone and counted; no host writes nothing.
    """
    if not host:
        return {"nodes": 0, "edges": 0, "link_refusals": 0}
    problem = declaration_problem(LINK_CONTRACT, "peer", "ManagedHost", HAS_LINK_KEY)
    if problem is not None:
        raise problem
    contract = get_contract(LINK_CONTRACT)
    try:
        key = normalize_key(contract, host)
    except LinkContractError:
        return {"nodes": 0, "edges": 0, "link_refusals": 1}
    node_id = key_node_id(contract, key)
    result = await STREAM.entities(
        [
            {
                "id": node_id,
                "node_type": LINK_KEY_NODE_TYPE,
                "contract": contract.name,
                "key": key,
            }
        ],
        [{"source": _host_id(host), "target": node_id, "relationship": HAS_LINK_KEY}],
        ingest=ingest,
    )
    return {**(result or {}), "link_refusals": 0}


async def ingest_temperature_readings(
    readings: list[dict[str, Any]],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map temperature-read envelopes → ``:TemperatureReading`` timeseries nodes.

    Each reading is a fan-manager result dict, e.g.
    ``{"response": 63.0, "command": "sensors -j", "status": 200}`` (optionally carrying
    ``observed_at`` / ``fan_level``). Links every sample to the ``:ManagedHost`` +
    ``:FanController`` and, when a ``fan_level`` is present, emits the derived
    ``:FanSpeedSetting`` and the ``:triggeredSetting`` link.
    """
    if not readings:
        return {"nodes": 0, "edges": 0}
    entities, relationships = _host_and_controller(host)
    hid = _host_id(host)
    for reading in readings or []:
        temp = reading.get("celsius", reading.get("response"))
        if temp is None:
            continue
        at = reading.get("observed_at") or _now()
        rid = f"fan:tempreading:{host or 'localhost'}:{at}"
        entities.append(
            {
                "id": rid,
                "node_type": "TemperatureReading",
                "celsius": temp,
                "observedAt": at,
                "command": reading.get("command"),
                "sensorStatus": "ok" if reading.get("status") == 200 else "error",
            }
        )
        relationships.append(
            {"source": rid, "target": hid, "relationship": "readingForHost"}
        )
        level = reading.get("fan_level")
        if level is not None:
            sid = f"fan:setting:{host or 'localhost'}:{at}"
            entities.append(
                {
                    "id": sid,
                    "node_type": "FanSpeedSetting",
                    "fanLevel": level,
                    "observedAt": at,
                }
            )
            relationships.append(
                {"source": sid, "target": hid, "relationship": "appliedToHost"}
            )
            relationships.append(
                {"source": rid, "target": sid, "relationship": "triggeredSetting"}
            )
    if len(entities) <= 2:  # only the host/controller scaffold — no real samples
        return {"nodes": 0, "edges": 0}
    return await STREAM.entities(entities, relationships, ingest=ingest)


async def ingest_fan_settings(
    settings: list[dict[str, Any]],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map fan-level write results → ``:FanSpeedSetting`` timeseries nodes.

    Each setting: ``{"fan_level": 42, "command": "ipmitool raw ...", "observed_at"?: ...}``.
    """
    if not settings:
        return {"nodes": 0, "edges": 0}
    entities, relationships = _host_and_controller(host)
    hid = _host_id(host)
    for setting in settings or []:
        level = setting.get("fan_level")
        if level is None:
            continue
        at = setting.get("observed_at") or _now()
        sid = f"fan:setting:{host or 'localhost'}:{at}"
        entities.append(
            {
                "id": sid,
                "node_type": "FanSpeedSetting",
                "fanLevel": level,
                "observedAt": at,
                "command": setting.get("command"),
            }
        )
        relationships.append(
            {"source": sid, "target": hid, "relationship": "appliedToHost"}
        )
    if len(entities) <= 2:  # only the host/controller scaffold — no real samples
        return {"nodes": 0, "edges": 0}
    return await STREAM.entities(entities, relationships, ingest=ingest)


async def ingest_sensor_readings(
    sensors: list[dict[str, Any]],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map parsed IPMI SDR sensor rows → ``:SensorReading`` nodes.

    Each sensor: ``{"name": "Fan1 RPM", "value": 5000, "unit": "RPM", "type"?: "Fan",
    "status"?: "ok"}`` (as produced by :func:`parse_sensor_list`). Fan-type sensors get
    ``fanRpm``; temperature-type sensors get ``celsius``.
    """
    if not sensors:
        return {"nodes": 0, "edges": 0}
    entities, relationships = _host_and_controller(host)
    hid = _host_id(host)
    at = _now()
    for idx, sensor in enumerate(sensors or []):
        name = sensor.get("name")
        if not name:
            continue
        stype = sensor.get("type") or _classify_sensor(name, sensor.get("unit"))
        sid = f"fan:sensor:{host or 'localhost'}:{name}:{at}:{idx}"
        node: dict[str, Any] = {
            "id": sid,
            "node_type": "SensorReading",
            "sensor_type": stype,
            "sensorName": name,
            "sensorType": stype,
            "sensorStatus": sensor.get("status"),
            "observedAt": at,
        }
        value = sensor.get("value")
        if value is not None:
            if stype == "Fan":
                node["fanRpm"] = value
            elif stype == "Temperature":
                node["celsius"] = value
        entities.append(node)
        relationships.append(
            {"source": sid, "target": hid, "relationship": "readingForHost"}
        )
    if len(entities) <= 2:  # only the host/controller scaffold — no real samples
        return {"nodes": 0, "edges": 0}
    return await STREAM.entities(entities, relationships, ingest=ingest)


def _engine() -> Any | None:
    """Read-side graph engine hook; reads are unavailable without an arbora-served engine.

    ``scion_sdk`` owns the write/ingest path only, so this returns ``None`` and
    :func:`read_thermal_trends` degrades to ``[]`` (callers already treat that as no history).
    """
    return None


def _parse_ts(value: Any) -> float | None:
    """Parse an ``observedAt`` ISO-8601 (``...Z``) timestamp into epoch seconds."""
    if not value:
        return None
    try:
        return time.mktime(time.strptime(str(value), "%Y-%m-%dT%H:%M:%SZ"))
    except (TypeError, ValueError):
        return None


async def ingest_thermal_trend(
    trend: dict[str, Any],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write ONE distilled hourly window as a clean, numeric ``:ThermalTrend`` node.

    Unlike a raw :TemperatureReading, this keeps min/avg/max °C + avg fan + sample count as
    first-class numeric fields (plus ``host``/``observedAt``) so the derivation loop
    (:mod:`fan_manager.kg_control`) can read them straight back via ``get_nodes_by_label``.
    ``trend`` uses the in-loop keys: ``min_temp``/``max_temp``/``avg_temp``/``avg_fan``/
    ``fan_mode``/``samples``/``window_s``.
    """
    at = trend.get("observed_at") or _now()
    tid = f"fan:trend:{host or 'localhost'}:{at}"
    entities, relationships = _host_and_controller(host)
    entities.append(
        {
            "id": tid,
            "node_type": "ThermalTrend",
            "host": host or "localhost",
            "avgCelsius": trend.get("avg_temp"),
            "minCelsius": trend.get("min_temp"),
            "maxCelsius": trend.get("max_temp"),
            "avgFan": trend.get("avg_fan"),
            "fanMode": trend.get("fan_mode"),
            "samples": trend.get("samples"),
            "windowS": trend.get("window_s"),
            "observedAt": at,
        }
    )
    relationships.append(
        {
            "source": tid,
            "target": _host_id(host),
            "relationship": "readingForHost",
        }
    )
    return await STREAM.entities(entities, relationships, ingest=ingest)


def read_thermal_trends(
    host: str | None,
    *,
    days: int = 14,
    limit: int = 0,
    engine: Any | None = None,
) -> list[dict[str, Any]]:
    """Read a host's recent ``:ThermalTrend`` rows (props dicts), oldest→newest.

    Best-effort: returns ``[]`` with no reachable engine. Filters to ``host`` and the last
    ``days``; the derivation loop reasons over these purely in Python.
    """
    eng = engine or _engine()
    if eng is None:
        return []
    try:
        rows = eng.get_nodes_by_label("ThermalTrend", limit) or []
    except Exception as e:  # read is best-effort
        logger.debug("Operation failed: error_type=%s", type(e).__name__)
        return []
    cutoff = time.time() - days * 86400
    out: list[dict[str, Any]] = []
    for _id, props in rows:
        if not isinstance(props, dict):
            continue
        if host and props.get("host") not in (host, None):
            continue
        ts = _parse_ts(props.get("observedAt"))
        if ts is not None and ts < cutoff:
            continue
        out.append(props)
    out.sort(key=lambda p: str(p.get("observedAt") or ""))
    return out


async def ingest_thermal_baseline(
    baseline: dict[str, Any],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write a learned :ThermalBaseline node (one per host, overwritten each pass)."""
    hid = _host_id(host)
    bid = f"fan:baseline:{host or 'localhost'}"
    entities = [
        {
            "id": bid,
            "node_type": "ThermalBaseline",
            "host": host or "localhost",
            "tempP50": baseline.get("temp_p50"),
            "tempP95": baseline.get("temp_p95"),
            "idleTemp": baseline.get("idle_temp"),
            "loadTemp": baseline.get("load_temp"),
            "avgFan": baseline.get("avg_fan"),
            "thermalInertia": baseline.get("thermal_inertia"),
            "windows": baseline.get("windows"),
            "computedAt": _now(),
        }
    ]
    rels = [{"source": bid, "target": hid, "relationship": "baselineForHost"}]
    return await STREAM.entities(entities, rels, ingest=ingest)


async def ingest_fan_policy(
    policy: dict[str, Any],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write a recommended/approved :FanControlPolicy node for a host."""
    hid = _host_id(host)
    pid = f"fan:policy:{host or 'localhost'}"
    entities = [
        {
            "id": pid,
            "node_type": "FanControlPolicy",
            "host": host or "localhost",
            "minTemperature": policy.get("cold"),
            "maxTemperature": policy.get("warm"),
            "minFanSpeed": policy.get("slow"),
            "maxFanSpeed": policy.get("fast"),
            "pollRate": policy.get("poll"),
            "approved": bool(policy.get("approved")),
            "rationale": policy.get("rationale"),
            "derivedAt": _now(),
        }
    ]
    rels = [{"source": hid, "target": pid, "relationship": "governedByPolicy"}]
    return await STREAM.entities(entities, rels, ingest=ingest)


async def ingest_thermal_anomaly(
    anomaly: dict[str, Any],
    *,
    host: str | None = None,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write a :ThermalAnomaly node (a host off its baseline) linked to the affected host."""
    hid = _host_id(host)
    at = _now()
    aid = f"fan:anomaly:{host or 'localhost'}:{at}"
    entities = [
        {
            "id": aid,
            "node_type": "ThermalAnomaly",
            "host": host or "localhost",
            "anomalyKind": anomaly.get("kind"),
            "zScore": anomaly.get("zscore"),
            "celsius": anomaly.get("observed_c"),
            "expectedCelsius": anomaly.get("expected_c"),
            "observedAt": at,
        }
    ]
    rels = [{"source": aid, "target": hid, "relationship": "affectsHost"}]
    return await STREAM.entities(entities, rels, ingest=ingest)


def _classify_sensor(name: str, unit: str | None) -> str:
    unit = (unit or "").lower()
    lname = name.lower()
    if "rpm" in unit or "fan" in lname:
        return "Fan"
    if "degrees" in unit or "temp" in lname or unit in {"c", "°c"}:
        return "Temperature"
    if "volt" in unit or "volt" in lname:
        return "Voltage"
    return "Unknown"


def parse_sensor_list(raw: str) -> list[dict[str, Any]]:
    """Parse ``ipmitool sensor list`` pipe-delimited output into sensor records.

    Rows look like ``Fan1 RPM | 5000.000 | RPM | ok | ...``. Non-numeric / 'na' values
    are surfaced as ``None`` so the timeseries still records presence + status.
    """
    records: list[dict[str, Any]] = []
    for line in (raw or "").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3 or not parts[0]:
            continue
        name, raw_val, unit = parts[0], parts[1], parts[2]
        status = parts[3] if len(parts) > 3 else None
        value: float | None
        try:
            value = float(raw_val)
        except (TypeError, ValueError):
            value = None
        records.append({"name": name, "value": value, "unit": unit, "status": status})
    return records

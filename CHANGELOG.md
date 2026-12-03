# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.4.13] - 2026-12-03

### Changed
- Add the read-only fan_manager_ipmi_inventory tool returning the inventory-probe-management/v1 payload (36 tools served).

## [2.4.12] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [2.4.11] - 2026-11-12

### Changed
- The hand-written `action`-routed tools `fan_manager_temperature`, `fan_manager_fan_control` and `fan_ingest_telemetry` are removed. Temperature and fan control are served as one typed tool per `Api` method (`fan_manager_get_temp`, `fan_manager_set_fan`, ...), and telemetry ingest as `fan_ingest_telemetry_temperature` and `fan_ingest_telemetry_sensors` (the names already served). The `TEMPERATURETOOL` and `FAN_CONTROLTOOL` toggles are gone with them.
- `Api.run_service` is removed from the client facade; `fan_manager.fan_manager.run_service` stays the daemon entry.
- Declare tool-use contracts, prompt and skill links, data locations and business roles; ship an operator and two business-role agent prompts in place of the placeholder specialist prompt; root every ontology class in a core class.
- Require `scion-sdk>=0.9.0,<0.10.0`.

## [2.4.10] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [2.4.8] - 2026-10-27

### Added
- Add the Fan Manager rapid-delivery development skill and its package-content contract test.

## [2.4.6] - 2026-10-26

### Fixed
- Enforce the read-only node endpoint's 405 method contract before bearer authentication.
- Require an explicit out-of-band BMC host and credentials before any IPMI write.

## [2.4.5] - 2026-10-24

### Changed
- Central connector migration: requires `agent-connector-sdk>=0.5.4`; server bootstrap, version, containers, ontology artifacts, security scaffold and pre-commit config are provided centrally.

## [Unreleased]

### Changed

- Renamed the fan-control tool toggle `FANCONTROLTOOL` -> `FAN_CONTROLTOOL` to
  match the framework-derived `<TAG>TOOL` convention (`register_<tag>_tools`),
  aligning the code-read surface with `.env.example`, `mcp_config.json`, and the
  README env-var table (CONCEPT:OS-5.72).

## [1.1.0] - 2026-06-10

### Added

- Action-routed dynamic MCP tools (`temperature`, `fan-control`) under
  `fan_manager/mcp/`, gated behind `TEMPERATURETOOL` / `FANCONTROLTOOL`.
- A2A agent server (`fan-manager-agent`) with `agent_data/IDENTITY.md` and an
  externalized system prompt in `prompts/main_agent.md`.
- Local-command facade `fan_manager.api_client.Api` and Pydantic `models`.
- Concept registry `CONCEPT:FAN-001` (Temperature) and `CONCEPT:FAN-002`
  (Fan Control), traced across code docstrings, `docs/concepts.md`, and
  `@pytest.mark.concept` test markers.
- Injectable `CommandRunner` seam for the `sensors`/`ipmitool` shell-out so the
  fan-control and temperature paths can be tested without monkeypatching
  `subprocess` globally.
- Negative-path, boundary, and contract tests for the action-routed MCP tools.
- Complete Environment Variables reference in `README.md` and `.env.example`.
- `logfire` observability dependency in the `agent` extra.
- Standardized docs site, Docker images, and packaging metadata.

### Changed

- Rebuilt `mcp_server.py` on `agent-utilities.create_mcp_server` (was a bespoke
  FastMCP server in `fan_manager_mcp.py`).
- Migrated the core dependency from `fastmcp` to `agent-utilities` (with
  `mcp`/`agent` extras); raised `requires-python` to `>=3.11,<3.15`.
- Cross-project concept references in `docs/concepts.md` are now listed as
  external bridge IDs (without the `CONCEPT:` marker prefix) so traceability
  tooling treats them as external rather than orphaned local concepts.

### Removed

- Legacy `fan_manager/fan_manager_mcp.py` (folded into the modular MCP layout).

## [1.0.9] - 2024-05-08

### Added

- Initial release: CLI fan controller and FastMCP server for Dell PowerEdge.

# CONN-FAN-MANAGER-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `fan-manager-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `fan_manager` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 1 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001`: the fan-manager-mcp console script (scion_sdk.cli:serve) loads the scion_sdk.connector entry point fan_manager:connector (fan_manager/__init__.py:90), whose SDK build_server serves the packaged skills, ontology and prompts as resources and prompts.
2. `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002`: the `fan-manager-mcp` console script (pyproject.toml) loads the `scion_sdk.connector` entry point -> fan_manager/__init__.py::connector -> the SDK default content registration serves the ontology modules, whose root classes extend core classes.
3. `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R003`: the ontology loader reads `fan_manager/ontology/` at server start; the engine imports the served pack and finds no redeclared core term.
4. `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R005`: MCP `prompts/list` -> `fan_manager/prompts/fan-manager-bmc-administrator.json` served by the SDK from the package.
5. `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R006`: MCP `prompts/list` -> `fan_manager/prompts/fan-manager-operator.json` served by the SDK from the package.
6. `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R007`: MCP `prompts/list` -> `fan_manager/prompts/fan-manager-thermal-engineer.json` served by the SDK from the package.

## Cross-repo seams

none. The cited owner rows are library capabilities the connector calls in process; spec.md names them.

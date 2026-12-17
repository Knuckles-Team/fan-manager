# CONN-FAN-MANAGER-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.infra.fan-manager — fan-manager

Owner: fan-manager. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `fan-manager-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `fan-manager-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
2. **Given** the packaged ontology modules, **When** the behaviour of row `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002` (ontology rolls up to core) is exercised, **Then** every class has a path to a core class. Test: `tests/test_ontology_core_rollup.py::test_every_class_rolls_up_to_core`.

### User Story 2 - The pack extends only the core ontology (Priority: P1)

The fleet operator and the engine rely on this behaviour of ``: its pack adds terms under the core ontology and declares no second copy of a core term. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `` connector built from the default branch, **When** `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` runs, **Then** the served Turtle declares none of the listed core terms.

### Edge Cases

- If `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002` is not met, its proving test fails: a class without a path to a core class.

## Requirements

- **FR-001**: Default content. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001`.
- **FR-002**: Ontology rolls up to core. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002`.
- **FR-003**: The pack extends only the core ontology. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R003`.
- **FR-004**: BMC administrator agent. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R005`.
- **FR-005**: Fan manager operator agent. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R006`.
- **FR-006**: Thermal engineer agent: hold server temperatures in range with the quietest safe fan speed. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R007`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001`.
- **SC-002**: Every packaged ontology class reaches a core class. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002`.
- **SC-003**: The served Turtle declares none of the listed core terms. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R003`.
- **SC-004**: The prompt `fan-manager-bmc-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R005`.
- **SC-005**: The prompt `fan-manager-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R006`.
- **SC-006**: The prompt `fan-manager-thermal-engineer` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R007`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R003` | plan.md Production caller chain | T-003 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-004 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |

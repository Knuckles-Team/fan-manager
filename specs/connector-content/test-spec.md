# CONN-FAN-MANAGER-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R002` | `tests/test_ontology_core_rollup.py` | Every class of every module has a path to a core class. |
| T-003 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R003` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The served Turtle declares none of the listed core terms. |
| T-004 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R005` | `tests/test_agent_rows.py` | The prompt `fan-manager-bmc-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-005 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R006` | `tests/test_agent_rows.py` | The prompt `fan-manager-operator` has exactly one row and the row names only tools the prompt holds. |
| T-006 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R007` | `tests/test_agent_rows.py` | The prompt `fan-manager-thermal-engineer` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R008` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Row test entries

- `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R004`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R004` | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R004` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R004` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-FAN-MANAGER-CONNECTOR-CONTENT-R005` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |

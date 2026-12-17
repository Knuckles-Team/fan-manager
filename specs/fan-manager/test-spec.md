# CONN-FAN-MANAGER — Test specification

Governing spec: [spec.md](spec.md).

| Requirement | Level | Proving test |
|---|---|---|
| `CONN-FAN-MANAGER-R001` | Unit | `tests/test_served_surface_keeps_ingest.py` rows R001.1 to R001.5 pass. |
| `CONN-FAN-MANAGER-R001.1` | Unit | `tests/test_served_surface_keeps_ingest.py::test_ingest_telemetry_actions_are_served_as_tools` must pass. |
| `CONN-FAN-MANAGER-R001.2` | Unit | `tests/test_served_surface_keeps_ingest.py::test_run_service_is_not_a_tool` must pass. |
| `CONN-FAN-MANAGER-R001.3` | Unit | `tests/test_served_surface_keeps_ingest.py::test_sdk_floor_is_declared_for_the_split_surface` must pass. |
| `CONN-FAN-MANAGER-R001.4` | Integration | `tests/test_served_surface_keeps_ingest.py::test_client_lists_ingest_tools_through_the_real_server` must reach that call. |
| `CONN-FAN-MANAGER-R001.5` | Integration | `tests/test_served_surface_keeps_ingest.py::test_client_lists_ingest_tools_through_the_real_server` must pass. |
| `CONN-FAN-MANAGER-R002` | Unit | `tests/test_fleet_endpoints.py` rows R002.1 to R002.3 pass. |
| `CONN-FAN-MANAGER-R002.1` | Integration | `tests/test_fleet_endpoints.py::test_node_endpoint_serves_reads_and_refuses_writes` must pass. |
| `CONN-FAN-MANAGER-R002.2` | Unit | `tests/test_fleet_endpoints.py::test_node_read_operations_are_reads_only` must pass. |
| `CONN-FAN-MANAGER-R002.3` | Integration | `tests/test_fleet_endpoints.py::test_node_endpoint_requires_the_token` must pass. |
| `CONN-FAN-MANAGER-R003` | Unit | `tests/test_fleet_endpoints.py` rows R003.1 to R003.5 pass. |
| `CONN-FAN-MANAGER-R003.1` | Integration | `tests/test_fleet_endpoints.py::test_connector_aggregates_temperature_by_node` must pass. |
| `CONN-FAN-MANAGER-R003.2` | Integration | `tests/test_fleet_endpoints.py::test_connector_routes_inband_ipmi_reads` must pass. |
| `CONN-FAN-MANAGER-R003.3` | Unit | `tests/test_fleet_endpoints.py::test_connector_never_fans_out_writes` must pass. |
| `CONN-FAN-MANAGER-R003.4` | Unit | `tests/test_fleet_endpoints.py::test_unreachable_node_is_reported_not_raised` must pass. |
| `CONN-FAN-MANAGER-R003.5` | Unit | `tests/test_fleet_endpoints.py::test_hosts_map_through_the_url_template` must pass. |
| `CONN-FAN-MANAGER-R004` | Unit | `tests/test_engine_identity.py::test_trend_ingest_signs_as_the_configured_principal_and_audience` must pass. |
| `CONN-FAN-MANAGER-R005` | Unit | `tests/test_ingest_connector_name.py::test_ingest_binding_uses_the_onboarded_connector_name` must pass. |

The tests run against the production server object. They need no vendor requests.

## Machine roll-up proofs

- `CONN-FAN-MANAGER-R006`: `tests/test_ipmi_inventory.py::test_served_inventory_tool_returns_the_probe_schema` (planned; the owning change adds the test)
- `CONN-FAN-MANAGER-R006.1`: `tests/test_machine_rollup.py::test_managed_host_rolls_up_and_ingest_observes_the_host_key` (planned; the owning change adds the test)
- `CONN-FAN-MANAGER-R006.2`: `tests/test_ipmi_inventory.py::test_inventory_payload_matches_the_probe_schema` (planned; the owning change adds the test)
- `CONN-FAN-MANAGER-R006.3`: `tests/test_ipmi_inventory.py::test_served_tool_set_lists_the_inventory_tool` (planned; the owning change adds the test)
- `CONN-FAN-MANAGER-R006.4`: `tests/test_ipmi_inventory.py::test_served_inventory_tool_returns_the_probe_schema` (planned; the owning change adds the test)

## Row test entries

- `CONN-FAN-MANAGER-R007`: `tests/test_scion_sdk_served.py::test_the_installed_scion_sdk_satisfies_every_declared_requirement` — reads every scion-sdk requirement from pyproject.toml, asserts the installed scion-sdk satisfies each, and drives the SDK RefusalError the served refusals ride on.
- `CONN-FAN-MANAGER-R008`: `tests/test_link_emission.py::test_a_managed_host_mints_the_shared_host_key_through_the_contract` — ingests one host and asserts the key node id, its properties and the `hasLinkKey` edge from the managed host id, and replay stability; `::test_an_unusable_host_is_refused_for_that_edge_and_no_host_writes_nothing` asserts the per-edge refusal; `::test_the_served_declaration_reads_back` reads the served `connector://resources` declaration end to end; `::test_the_served_declaration_reads_back_with_its_edge` reads the served `connector://resources` declaration end to end and asserts the edge survives the round trip.
- `CONN-FAN-MANAGER-R009`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-FAN-MANAGER-R007` | n/a: the row reads a manifest and the installed distribution, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: an unsatisfied requirement fails the bound test whole | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-FAN-MANAGER-R007` (the bound test fails when the installed scion-sdk leaves a declared range) |
| `CONN-FAN-MANAGER-R008` | `CONN-FAN-MANAGER-R008` (a value that is no key is refused for that edge) | n/a: the row needs only the host name the tool was given | n/a: the key is a pure function of one record and holds no shared state | `CONN-FAN-MANAGER-R008` (one refused key leaves the record's other edges and every other record) | `CONN-FAN-MANAGER-R008` (the same record mints the same key node on every replay) | n/a: the sync budget of the SDK bounds the run and the row adds one key per record | n/a: the edge reads fields of records the read-only source tool already returned | `CONN-FAN-MANAGER-R008` (the bound test fails when the contract stops taking the declared class and role) |
| `CONN-FAN-MANAGER-R009` | `CONN-FAN-MANAGER-R009` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-FAN-MANAGER-R009` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |

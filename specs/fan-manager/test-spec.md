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

- `CONN-FAN-MANAGER-R009`: `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` (with the ceiling, grounding and privacy tests beside it): the committed source validates against its shape, stays inside the sentence ceiling, names the document each sentence echoes, and holds no private content.
- `CONN-FAN-MANAGER-R010`: `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` (with the release-asset embed test beside it): the recorded scene content digest matches the committed scene sources, and the README links the video by release asset URL.

- `CONN-FAN-MANAGER-R007`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved scion-sdk of 0.17 or newer, and imports the SDK RefusalError the served refusals ride on.
- `CONN-FAN-MANAGER-R008`: `tests/test_link_emission.py::test_a_managed_host_mints_the_shared_host_key_through_the_contract` — ingests one host and asserts the key node id, its properties and the `hasLinkKey` edge from the managed host id, and replay stability; `::test_an_unusable_host_is_refused_for_that_edge_and_no_host_writes_nothing` asserts the per-edge refusal; `::test_the_served_declaration_reads_back` reads the served `connector://resources` declaration end to end; `::test_the_served_declaration_reads_back_with_its_edge` reads the served `connector://resources` declaration end to end and asserts the edge survives the round trip.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-FAN-MANAGER-R007` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-FAN-MANAGER-R007` (the bound test fails when a pin drops below the 0.17 floor or the lock resolves an older release) |
| `CONN-FAN-MANAGER-R008` | `CONN-FAN-MANAGER-R008` (a value that is no key is refused for that edge) | n/a: the row needs only the host name the tool was given | n/a: the key is a pure function of one record and holds no shared state | `CONN-FAN-MANAGER-R008` (one refused key leaves the record's other edges and every other record) | `CONN-FAN-MANAGER-R008` (the same record mints the same key node on every replay) | n/a: the sync budget of the SDK bounds the run and the row adds one key per record | n/a: the edge reads fields of records the read-only source tool already returned | `CONN-FAN-MANAGER-R008` (the bound test fails when the contract stops taking the declared class and role) |
| `CONN-FAN-MANAGER-R009` | `CONN-FAN-MANAGER-R009` (an empty sentence or a broken palette color refuses, named by the bound test) | n/a: the bound test reads no external service | n/a: one test process reads the files | n/a: validation refuses before any upload | n/a: the suite reruns identically | n/a: the suite bounds the run | n/a: the test reads the checkout only | n/a: no state persists between releases |
| `CONN-FAN-MANAGER-R010` | `CONN-FAN-MANAGER-R010` (a stale digest refuses before any upload) | n/a: the README holds a plain release URL | n/a: one release cuts per version | n/a: a missing asset fails the release procedure | n/a: cutting the release is idempotent | n/a: the release procedure bounds the run | n/a: only the owner cuts a release | n/a: a removed release fails the embed check |

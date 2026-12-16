# CONN-FAN-MANAGER — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-FAN-MANAGER-R001 Ingest tools stay served.
- [x] T002 [US1] CONN-FAN-MANAGER-R001.1 Ingest actions served.
- [x] T003 [US1] CONN-FAN-MANAGER-R001.2 Daemon loop is not a tool.
- [x] T004 [US1] CONN-FAN-MANAGER-R001.3 Shared SDK floor.
- [x] T005 [US1] CONN-FAN-MANAGER-R001.4 Wiring.
- [x] T006 [US1] CONN-FAN-MANAGER-R001.5 Hot-path proof.
- [x] T007 [US1] CONN-FAN-MANAGER-R002 Per-node read endpoint.
- [x] T008 [US1] CONN-FAN-MANAGER-R002.1 Reads served, writes refused.
- [x] T009 [US1] CONN-FAN-MANAGER-R002.2 Read operations only.
- [x] T010 [US1] CONN-FAN-MANAGER-R002.3 Bearer token.
- [x] T011 [US1] CONN-FAN-MANAGER-R003 Connector aggregation.
- [x] T012 [US1] CONN-FAN-MANAGER-R003.1 Temperature by node.
- [x] T013 [US1] CONN-FAN-MANAGER-R003.2 In-band IPMI reads by node.
- [x] T014 [US1] CONN-FAN-MANAGER-R003.3 Writes stay guarded.
- [x] T015 [US1] CONN-FAN-MANAGER-R003.4 Dead node is typed.
- [x] T016 [US1] CONN-FAN-MANAGER-R003.5 Node names to endpoints.
- [x] T017 [US1] CONN-FAN-MANAGER-R004 Engine identity.
- [x] T018 [US1] CONN-FAN-MANAGER-R005 Ingest connector name.
- [ ] T019 [US1] CONN-FAN-MANAGER-R006 Machine roll-up and controller inventory (rollup).
- [ ] T020 [US1] CONN-FAN-MANAGER-R006.1 Managed host rolls up to the machine class.
- [ ] T021 [US1] CONN-FAN-MANAGER-R006.2 Controller inventory tool.
- [ ] T022 [US1] CONN-FAN-MANAGER-R006.3 Wiring.
- [ ] T023 [US1] CONN-FAN-MANAGER-R006.4 Hot-path proof: the served tool returns the schema.
- [x] T024 [US1] CONN-FAN-MANAGER-R007 Serve the scion-sdk 0.17 line: move the pin, relock, and bind the test.
- [ ] T025 [US1] CONN-FAN-MANAGER-R008 Emit the peer edge of the workload-inventory link for the managed host and bind the tests.
- [ ] T026 [US1] CONN-FAN-MANAGER-R009 Commit the narration source (docs/video/script.json + scene.json) and the scene content digest record.
- [ ] T027 [US1] CONN-FAN-MANAGER-R010 Bind the contract test, embed the video by release asset URL in README.md and keep the digest record in step with the sources.

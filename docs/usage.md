# Usage

## CLI

The classic continuous service polls temperature and adjusts the fans:

```bash
fan-manager --intensity 5 --cold 50 --warm 80 --slow 5 --fast 100 --poll-rate 24
```

| Flag | Meaning |
|------|---------|
| `-i, --intensity` | Temperature power intensity (logarithmic, 0-10) |
| `-c, --cold` | Minimum temperature for fan scaling (°C) |
| `-w, --warm` | Maximum temperature for fan scaling (°C) |
| `-s, --slow` | Minimum fan speed (0-100) |
| `-f, --fast` | Maximum fan speed (0-100) |
| `-p, --poll-rate` | Temperature poll rate (seconds) |

The service needs `ipmitool` and `lm-sensors` on the host, and privileges to send raw
IPMI commands to the BMC. If the temperature cannot be read, the automatic control
fails safe and sets the fans to the maximum speed.

### Local tools and fan policy

| Variable | Default | Meaning |
|----------|---------|---------|
| `IPMITOOL_PATH` | `ipmitool` | Path or name of the `ipmitool` binary used to drive the BMC. |
| `SENSORS_PATH` | `sensors` | Path or name of the `lm-sensors` binary used to read temperatures. |
| `FAN_MANAGER_POLICY_FILE` | unset | A JSON file of approved per-host fan policies the control loop applies. |
| `FAN_MANAGER_POLICY_REFRESH` | `20` | Re-read the policy file every N control-loop ticks; `0` never re-reads it. |
| `FAN_MANAGER_HOST` | the hostname | Name this host answers to in the policy file and in ingested records. |

The policy file maps a host name, or `"*"` for any host, to a curve:

```json
{"*": {"cold": 50, "warm": 80, "slow": 5, "fast": 100, "poll": 24, "approved": true}}
```

Only an entry with `approved` set is applied. Each value is clamped to a safe range,
and an incoherent curve (`cold` not below `warm`, or `slow` not below `fast`) is
ignored. A missing or unreadable file leaves the command-line values in force, so the
fail-safe curve always wins. The file is re-read while the service runs, so a new
policy takes effect without a restart.

### Thermal history in the knowledge graph

While the control loop runs it records thermal samples in the knowledge graph, on by
default and never allowed to disturb the loop. Samples are collected in memory and
distilled into one trend record (minimum, maximum and average temperature, average fan
level and sample count) per window, so the graph keeps long-term patterns rather than
every reading. `FAN_MANAGER_KG_INGEST=false` turns it off, and
`FAN_MANAGER_KG_AGGREGATE_S` sets the window in seconds (default `3600`).

### Fleet control

A daemon can serve a read-only per-node HTTP endpoint so a connector running away from
the BMC can read that node's temperature and BMC state. The endpoint answers `GET` only;
every other method returns 405, and no fan, power, BMC user or raw IPMI write is exposed.

| Variable | Meaning |
|----------|---------|
| `FAN_MANAGER_NODE_API_PORT` | Serve the node endpoint on this port (set it on each node's daemon). |
| `FAN_MANAGER_NODE_API_BIND` | Address to bind; the default is loopback, so set the node's own address. |
| `FAN_MANAGER_NODE_API_TOKEN` | When set, every request except `/health` must carry `Authorization: Bearer <token>`; the connector sends the same token. |
| `FAN_MANAGER_HOSTS` | Comma-separated node names the connector reads from. An in-band read goes to every node and the answers are keyed by node name. |
| `FAN_MANAGER_NODE_URL_TEMPLATE` | Maps one node name to its endpoint, for example `http://{host}.example.com:9180`. An entry that is already an `http(s)://` URL is used as is. |

Writes are never fanned out across nodes.

The `fan-manager-control` command runs one learn, recommend and flag pass over
`FAN_MANAGER_HOSTS` (or `--hosts`), looking back `--days` days (default 14). It only
reports unless you pass `--apply`, which allows bounded auto-approval of
recommendations. `FAN_MANAGER_CURVE` overrides the current curve it compares against
with a JSON object, and `FAN_MANAGER_NOTIFY_URL` receives a best-effort notification
for its findings.

## The `Api` facade

```python
from fan_manager.api_client import Api

api = Api()
api.get_temp()                 # {"response": 64.0, "command": "sensors -j", "status": 200}
api.set_fan(fan_level=40)      # set fans to 40%
api.auto_set_fan_speed(minimum_fan_speed=5, maximum_fan_speed=100)
```

## MCP tools

The MCP server exposes one typed tool per operation. Arguments are passed by name.

### Temperature (`CONCEPT:FM-OS.governance.service-reads-temperature-through`)

```json
{ "tool": "fan_manager_get_temp", "arguments": {} }
```

```json
{ "tool": "fan_manager_get_core_temp", "arguments": { "cpus": ["coretemp-isa-0000"], "sensors": {} } }
```

### Fan control (`CONCEPT:FM-OS.governance.service-writes-fan-level`)

```json
{ "tool": "fan_manager_set_fan", "arguments": { "fan_level": 40 } }
```

```json
{ "tool": "fan_manager_auto_set_fan_speed", "arguments": { "minimum_fan_speed": 5, "maximum_fan_speed": 100, "minimum_temperature": 50, "maximum_temperature": 80, "temperature_power": 5 } }
```

## Running the MCP server

```bash
fan-manager-mcp                                              # stdio (default)
fan-manager-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

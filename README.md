# Fan Manager

[Pages](https://knuckles-team.github.io/fan-manager/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=fan-manager) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/fan-manager)](https://pypi.org/project/fan-manager/) [![License](https://img.shields.io/pypi/l/fan-manager)](LICENSE) [![CI](https://github.com/Knuckles-Team/fan-manager/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/fan-manager/actions/workflows/connector.yml)

Read temperatures and sensors, set fan speed and control power, boot device and event logs of servers through their management controllers (IPMI).

## What you can ask

- What is the hottest CPU core temperature on this server right now?
- Set the fans to 40 percent and tell me whether the temperature holds.
- Is the server on node-b powered on, and what does its event log say?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Fan Manager tools")`. Arbora serves this connector as the fleet server `fan-manager`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `fan-manager`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install fan-manager
fan-manager --transport stdio
```

## Example

Returns the highest CPU core temperature the server reports; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "fan-manager",
        "tool": "fan_manager_get_temp",
        "arguments": {},
    },
)
```

## Tools by purpose

36 tools; 16 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Temperature | Read the current highest CPU core temperature. | none |
| Fan control | Set the fans to a fixed level or let them follow the temperature automatically. | `fan_manager_auto_set_fan_speed`, `fan_manager_set_fan` |
| Sensors | List the management controller's sensors, readings and thresholds, in full or by type. | none |
| Power | Read the power state, power on, soft shut down, power off, power cycle or hard reset a server. | `fan_manager_ipmi_power_cycle`, `fan_manager_ipmi_power_off`, `fan_manager_ipmi_power_on`, `fan_manager_ipmi_power_reset`, `fan_manager_ipmi_power_soft` |
| Event log | Read the system event log and its capacity, or clear it. | `fan_manager_ipmi_sel_clear` |
| Chassis | Blink the identify light or choose the next boot device. | `fan_manager_ipmi_chassis_identify`, `fan_manager_ipmi_chassis_set_boot_device` |
| Controller | Read controller firmware information, run its self-test or reset it, and read the inventory facts. | `fan_manager_ipmi_mc_reset_cold`, `fan_manager_ipmi_mc_reset_warm` |
| Controller network and console | Read or set the controller's network parameters, read or close Serial-over-LAN sessions, send raw commands. | `fan_manager_ipmi_lan_set`, `fan_manager_ipmi_send_raw`, `fan_manager_ipmi_sol_deactivate` |
| Controller users | List controller users, enable or disable them and set their passwords. | `fan_manager_ipmi_user_disable`, `fan_manager_ipmi_user_enable`, `fan_manager_ipmi_user_set_password` |
| Knowledge graph | Load the current temperature and the full sensor table into the knowledge graph. | `fan_ingest_telemetry_sensors`, `fan_ingest_telemetry_temperature` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `FAN_MANAGER_HOSTS` | no | Comma-separated nodes to control from one place; each node runs a small agent. Leave unset to control the local machine. |
| `FAN_MANAGER_NODE_API_TOKEN` | no | Bearer token that nodes require and the connector sends. |
| `FAN_MANAGER_NODE_URL_TEMPLATE` | no | Address pattern used to reach each node named in FAN_MANAGER_HOSTS. |
| `FAN_MANAGER_CURVE` | no | Temperature to fan level curve used for automatic fan speed. |
| `FAN_MANAGER_POLICY_FILE` | no | Path to a JSON fan policy file. |
| `IPMITOOL_PATH` | no | Path to the ipmitool program (default: ipmitool on the path). |
| `FAN_MANAGER_NOTIFY_URL` | no | Address that receives alerts about hot or failing nodes. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).

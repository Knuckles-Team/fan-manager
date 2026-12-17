"""What Fan Manager provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.

The ``PROFILE`` block is what the README and the connector page are rendered from.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Read temperatures and sensors, set fan speed and control power, boot device and event logs "
        "of servers through their management controllers (IPMI)."
    ),
    asks=(
        "What is the hottest CPU core temperature on this server right now?",
        "Set the fans to 40 percent and tell me whether the temperature holds.",
        "Is the server on node-b powered on, and what does its event log say?",
    ),
    example=ProfileExample(
        tool="fan_manager_get_temp",
        arguments={},
        text="Returns the highest CPU core temperature the server reports; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Temperature",
            can_do="Read the current highest CPU core temperature.",
            tools=("fan_manager_get_temp", "fan_manager_get_core_temp"),
        ),
        ProfilePurpose(
            purpose="Fan control",
            can_do="Set the fans to a fixed level or let them follow the temperature automatically.",
            tools=("fan_manager_set_fan", "fan_manager_auto_set_fan_speed"),
        ),
        ProfilePurpose(
            purpose="Sensors",
            can_do="List the management controller's sensors, readings and thresholds, in full or by type.",
            tools=("fan_manager_ipmi_sensors_*",),
        ),
        ProfilePurpose(
            purpose="Power",
            can_do="Read the power state, power on, soft shut down, power off, power cycle or hard reset a server.",
            tools=("fan_manager_ipmi_power_*",),
        ),
        ProfilePurpose(
            purpose="Event log",
            can_do="Read the system event log and its capacity, or clear it.",
            tools=("fan_manager_ipmi_sel_*",),
        ),
        ProfilePurpose(
            purpose="Chassis",
            can_do="Blink the identify light or choose the next boot device.",
            tools=("fan_manager_ipmi_chassis_*",),
        ),
        ProfilePurpose(
            purpose="Controller",
            can_do="Read controller firmware information, run its self-test or reset it, and read the inventory facts.",
            tools=("fan_manager_ipmi_mc_*", "fan_manager_ipmi_inventory"),
        ),
        ProfilePurpose(
            purpose="Controller network and console",
            can_do="Read or set the controller's network parameters, read or close Serial-over-LAN sessions, send raw commands.",
            tools=("fan_manager_ipmi_lan_*", "fan_manager_ipmi_sol_*", "fan_manager_ipmi_send_raw"),
        ),
        ProfilePurpose(
            purpose="Controller users",
            can_do="List controller users, enable or disable them and set their passwords.",
            tools=("fan_manager_ipmi_user_*",),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load the current temperature and the full sensor table into the knowledge graph.",
            tools=("fan_ingest_telemetry_*",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="FAN_MANAGER_HOSTS",
            required=False,
            meaning="Comma-separated nodes to control from one place; each node runs a small agent. Leave unset to control the local machine.",
            example="node-a,node-b",
        ),
        ProfileSetting(
            name="FAN_MANAGER_NODE_API_TOKEN",
            required=False,
            meaning="Bearer token that nodes require and the connector sends.",
            example="your-node-token",
        ),
        ProfileSetting(
            name="FAN_MANAGER_NODE_URL_TEMPLATE",
            required=False,
            meaning="Address pattern used to reach each node named in FAN_MANAGER_HOSTS.",
        ),
        ProfileSetting(
            name="FAN_MANAGER_CURVE",
            required=False,
            meaning="Temperature to fan level curve used for automatic fan speed.",
        ),
        ProfileSetting(
            name="FAN_MANAGER_POLICY_FILE",
            required=False,
            meaning="Path to a JSON fan policy file.",
            example="/policy/fan-policy.json",
        ),
        ProfileSetting(
            name="IPMITOOL_PATH",
            required=False,
            meaning="Path to the ipmitool program (default: ipmitool on the path).",
            example="/usr/bin/ipmitool",
        ),
        ProfileSetting(
            name="FAN_MANAGER_NOTIFY_URL",
            required=False,
            meaning="Address that receives alerts about hot or failing nodes.",
            example="https://alerts.example.com/hook",
        ),
    ),
)

DECLARATION = ConnectorDeclaration(
    title="Fan Manager",
    profile=PROFILE,
    capabilities=(
        CapabilityClaim(id="host.management_inventory", tool="fan_manager_ipmi_inventory", arguments={'address': 'host'}),
    ),
    dashboard=DashboardCard(widget_type="fan_manager", name="Fan Manager", category="Infrastructure", icon="fan", env_prefix="FAN_MANAGER"),
)

"""What Fan Manager provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration(
    title="Fan Manager",
    capabilities=(
        CapabilityClaim(id="host.management_inventory", tool="fan_manager_ipmi_inventory", arguments={'address': 'host'}),
    ),
    dashboard=DashboardCard(widget_type="fan_manager", name="Fan Manager", category="Infrastructure", icon="fan", env_prefix="FAN_MANAGER"),
)

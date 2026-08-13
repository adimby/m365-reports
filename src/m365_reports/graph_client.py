"""Live Microsoft Graph collection.

Only used for ``--source live``. Requires an Entra ID app registration with
application permissions (``User.Read.All``, ``Group.Read.All``,
``Organization.Read.All``, ``AuditLog.Read.All``) and client credentials
supplied via environment variables:

* ``M365_TENANT_ID``
* ``M365_CLIENT_ID``
* ``M365_CLIENT_SECRET``

Imports of the Azure/Graph SDKs are done lazily so that offline sample mode and
the unit tests never require network access or credentials.
"""

from __future__ import annotations

import asyncio
import os
from typing import Any

GRAPH_SCOPE = ["https://graph.microsoft.com/.default"]


class MissingCredentialsError(RuntimeError):
    """Raised when live collection is requested without credentials."""


def _credentials_from_env() -> tuple[str, str, str]:
    tenant_id = os.environ.get("M365_TENANT_ID")
    client_id = os.environ.get("M365_CLIENT_ID")
    client_secret = os.environ.get("M365_CLIENT_SECRET")
    missing = [
        name
        for name, value in (
            ("M365_TENANT_ID", tenant_id),
            ("M365_CLIENT_ID", client_id),
            ("M365_CLIENT_SECRET", client_secret),
        )
        if not value
    ]
    if missing:
        raise MissingCredentialsError(
            "Missing environment variables for live collection: " + ", ".join(missing)
        )
    return tenant_id, client_id, client_secret  # type: ignore[return-value]


def _build_client():
    from azure.identity import ClientSecretCredential
    from msgraph import GraphServiceClient

    tenant_id, client_id, client_secret = _credentials_from_env()
    credential = ClientSecretCredential(
        tenant_id=tenant_id,
        client_id=client_id,
        client_secret=client_secret,
    )
    return GraphServiceClient(credentials=credential, scopes=GRAPH_SCOPE)


async def _collect_async() -> dict[str, Any]:
    client = _build_client()

    org_resp = await client.organization.get()
    org = (org_resp.value or [None])[0]
    organization = {
        "displayName": getattr(org, "display_name", "") if org else "",
        "tenantId": getattr(org, "id", "") if org else "",
        "country": getattr(org, "country_letter_code", "") if org else "",
        "verifiedDomains": [
            d.name for d in (getattr(org, "verified_domains", None) or []) if d.name
        ]
        if org
        else [],
    }

    users_resp = await client.users.get()
    users = []
    for u in users_resp.value or []:
        users.append(
            {
                "displayName": u.display_name,
                "userPrincipalName": u.user_principal_name,
                "accountEnabled": bool(u.account_enabled),
                "userType": u.user_type or "Member",
                "assignedLicenses": [
                    lic.sku_id for lic in (u.assigned_licenses or []) if lic.sku_id
                ],
                "lastSignInDateTime": None,
                "mfaRegistered": None,
            }
        )

    groups_resp = await client.groups.get()
    groups = []
    for g in groups_resp.value or []:
        groups.append(
            {
                "displayName": g.display_name,
                "groupTypes": g.group_types or [],
                "mailEnabled": bool(g.mail_enabled),
                "securityEnabled": bool(g.security_enabled),
                "membersCount": None,
            }
        )

    skus_resp = await client.subscribed_skus.get()
    skus = []
    for s in skus_resp.value or []:
        skus.append(
            {
                "skuPartNumber": s.sku_part_number,
                "consumedUnits": s.consumed_units or 0,
                "prepaidUnits": {
                    "enabled": getattr(s.prepaid_units, "enabled", 0) if s.prepaid_units else 0
                },
            }
        )

    return {
        "organization": organization,
        "users": users,
        "groups": groups,
        "subscribedSkus": skus,
    }


def collect_live() -> dict[str, Any]:
    """Collect a tenant snapshot from Microsoft Graph (blocking)."""
    return asyncio.run(_collect_async())

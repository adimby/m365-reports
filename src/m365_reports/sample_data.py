"""A representative, fully synthetic Microsoft 365 tenant snapshot.

Used for offline demos and tests so the report pipeline can run end to end
without any tenant credentials or network access. No real data is included.
"""

from __future__ import annotations

from typing import Any


def sample_tenant() -> dict[str, Any]:
    """Return a synthetic tenant snapshot in the internal data model."""
    return {
        "organization": {
            "displayName": "Contoso (Sample Tenant)",
            "tenantId": "00000000-0000-0000-0000-000000000000",
            "country": "FR",
            "verifiedDomains": ["contoso.onmicrosoft.com", "contoso.com"],
        },
        "users": [
            {
                "displayName": "Alice Martin",
                "userPrincipalName": "alice.martin@contoso.com",
                "accountEnabled": True,
                "userType": "Member",
                "assignedLicenses": ["ENTERPRISEPACK"],
                "lastSignInDateTime": "2026-08-11T09:12:00Z",
                "mfaRegistered": True,
            },
            {
                "displayName": "Bruno Lefevre",
                "userPrincipalName": "bruno.lefevre@contoso.com",
                "accountEnabled": True,
                "userType": "Member",
                "assignedLicenses": ["ENTERPRISEPACK", "EMS"],
                "lastSignInDateTime": "2026-08-12T17:45:00Z",
                "mfaRegistered": True,
            },
            {
                "displayName": "Chloe Dubois",
                "userPrincipalName": "chloe.dubois@contoso.com",
                "accountEnabled": True,
                "userType": "Member",
                "assignedLicenses": ["SPB"],
                "lastSignInDateTime": "2026-05-02T08:00:00Z",
                "mfaRegistered": False,
            },
            {
                "displayName": "David N'Guyen",
                "userPrincipalName": "david.nguyen@contoso.com",
                "accountEnabled": True,
                "userType": "Member",
                "assignedLicenses": [],
                "lastSignInDateTime": "2026-08-10T14:30:00Z",
                "mfaRegistered": False,
            },
            {
                "displayName": "Emma Rossi",
                "userPrincipalName": "emma.rossi@contoso.com",
                "accountEnabled": False,
                "userType": "Member",
                "assignedLicenses": ["ENTERPRISEPACK"],
                "lastSignInDateTime": "2025-11-20T10:15:00Z",
                "mfaRegistered": True,
            },
            {
                "displayName": "Partner Guest (Fabrikam)",
                "userPrincipalName": "guest_fabrikam#EXT#@contoso.onmicrosoft.com",
                "accountEnabled": True,
                "userType": "Guest",
                "assignedLicenses": [],
                "lastSignInDateTime": "2026-03-01T11:05:00Z",
                "mfaRegistered": True,
            },
        ],
        "groups": [
            {
                "displayName": "All Employees",
                "groupTypes": ["Unified"],
                "mailEnabled": True,
                "securityEnabled": False,
                "membersCount": 5,
            },
            {
                "displayName": "Finance Security",
                "groupTypes": [],
                "mailEnabled": False,
                "securityEnabled": True,
                "membersCount": 3,
            },
            {
                "displayName": "Project Migration",
                "groupTypes": ["Unified"],
                "mailEnabled": True,
                "securityEnabled": False,
                "membersCount": 4,
            },
        ],
        "subscribedSkus": [
            {
                "skuPartNumber": "ENTERPRISEPACK",
                "consumedUnits": 3,
                "prepaidUnits": {"enabled": 5},
            },
            {
                "skuPartNumber": "SPB",
                "consumedUnits": 1,
                "prepaidUnits": {"enabled": 10},
            },
            {
                "skuPartNumber": "EMS",
                "consumedUnits": 1,
                "prepaidUnits": {"enabled": 5},
            },
        ],
    }

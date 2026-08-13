"""Turn a tenant snapshot into audit deliverables (HTML / CSV / JSON)."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from jinja2 import Environment, select_autoescape

STALE_SIGN_IN_DAYS = 90


def _parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def compute_summary(data: dict[str, Any], *, now: datetime | None = None) -> dict[str, Any]:
    """Compute the audit metrics used across every deliverable."""
    now = now or datetime.now(timezone.utc)
    stale_cutoff = now - timedelta(days=STALE_SIGN_IN_DAYS)

    users = data.get("users", [])
    members = [u for u in users if u.get("userType") != "Guest"]
    guests = [u for u in users if u.get("userType") == "Guest"]
    enabled = [u for u in users if u.get("accountEnabled")]
    disabled = [u for u in users if not u.get("accountEnabled")]
    licensed = [u for u in users if u.get("assignedLicenses")]

    unlicensed_enabled_members = [
        u for u in members
        if u.get("accountEnabled") and not u.get("assignedLicenses")
    ]
    no_mfa = [
        u for u in members
        if u.get("accountEnabled") and not u.get("mfaRegistered")
    ]

    stale = []
    for u in users:
        dt = _parse_dt(u.get("lastSignInDateTime"))
        if dt is not None and dt < stale_cutoff:
            stale.append(u)

    groups = data.get("groups", [])
    m365_groups = [g for g in groups if "Unified" in (g.get("groupTypes") or [])]
    security_groups = [g for g in groups if g.get("securityEnabled")]

    licenses = []
    for sku in data.get("subscribedSkus", []):
        total = (sku.get("prepaidUnits") or {}).get("enabled", 0) or 0
        consumed = sku.get("consumedUnits", 0) or 0
        utilization = round(consumed / total * 100, 1) if total else 0.0
        licenses.append(
            {
                "skuPartNumber": sku.get("skuPartNumber", "UNKNOWN"),
                "consumed": consumed,
                "total": total,
                "available": max(total - consumed, 0),
                "utilization": utilization,
            }
        )

    return {
        "total_users": len(users),
        "enabled_users": len(enabled),
        "disabled_users": len(disabled),
        "member_users": len(members),
        "guest_users": len(guests),
        "licensed_users": len(licensed),
        "unlicensed_enabled_members": len(unlicensed_enabled_members),
        "users_without_mfa": len(no_mfa),
        "stale_users": len(stale),
        "total_groups": len(groups),
        "m365_groups": len(m365_groups),
        "security_groups": len(security_groups),
        "licenses": licenses,
        "findings": {
            "no_mfa": [u["userPrincipalName"] for u in no_mfa],
            "stale": [u["userPrincipalName"] for u in stale],
            "unlicensed_enabled_members": [
                u["userPrincipalName"] for u in unlicensed_enabled_members
            ],
        },
    }


_HTML_TEMPLATE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>M365 Audit - {{ org.displayName }}</title>
<style>
  :root { --bg:#0f172a; --card:#1e293b; --muted:#94a3b8; --accent:#38bdf8;
          --ok:#22c55e; --warn:#f59e0b; --bad:#ef4444; --text:#e2e8f0; }
  * { box-sizing: border-box; }
  body { margin:0; font-family: -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
         background: var(--bg); color: var(--text); }
  header { padding: 28px 32px; background: linear-gradient(135deg,#0369a1,#1e293b); }
  header h1 { margin:0 0 6px; font-size: 24px; }
  header .sub { color:#cbd5e1; font-size:14px; }
  main { padding: 24px 32px 48px; max-width: 1100px; margin:0 auto; }
  h2 { font-size:16px; text-transform:uppercase; letter-spacing:.05em;
       color:var(--muted); margin:32px 0 12px; }
  .cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:14px; }
  .card { background:var(--card); border-radius:12px; padding:18px; border:1px solid #334155; }
  .card .n { font-size:30px; font-weight:700; }
  .card .l { color:var(--muted); font-size:13px; margin-top:4px; }
  .card.warn .n { color:var(--warn); }
  .card.bad .n { color:var(--bad); }
  table { width:100%; border-collapse:collapse; background:var(--card);
          border-radius:12px; overflow:hidden; border:1px solid #334155; }
  th, td { text-align:left; padding:10px 14px; border-bottom:1px solid #334155; font-size:14px; }
  th { color:var(--muted); text-transform:uppercase; font-size:12px; letter-spacing:.04em; }
  tr:last-child td { border-bottom:none; }
  .pill { display:inline-block; padding:2px 10px; border-radius:999px; font-size:12px; font-weight:600; }
  .pill.on { background:rgba(34,197,94,.15); color:var(--ok); }
  .pill.off { background:rgba(239,68,68,.15); color:var(--bad); }
  .pill.guest { background:rgba(56,189,248,.15); color:var(--accent); }
  .bar { height:8px; background:#334155; border-radius:6px; overflow:hidden; }
  .bar > span { display:block; height:100%; background:var(--accent); }
  footer { color:var(--muted); font-size:12px; padding:16px 32px 32px; text-align:center; }
</style>
</head>
<body>
<header>
  <h1>Audit Microsoft 365 &mdash; {{ org.displayName }}</h1>
  <div class="sub">
    Tenant {{ org.tenantId }} &middot; Domaines : {{ org.verifiedDomains | join(", ") }}
    &middot; Genere le {{ generated_at }} &middot; Source : {{ source }}
  </div>
</header>
<main>
  <h2>Synthese des utilisateurs</h2>
  <div class="cards">
    <div class="card"><div class="n">{{ s.total_users }}</div><div class="l">Utilisateurs</div></div>
    <div class="card"><div class="n">{{ s.enabled_users }}</div><div class="l">Actifs</div></div>
    <div class="card"><div class="n">{{ s.guest_users }}</div><div class="l">Invites</div></div>
    <div class="card"><div class="n">{{ s.licensed_users }}</div><div class="l">Sous licence</div></div>
    <div class="card {{ 'bad' if s.users_without_mfa else '' }}">
      <div class="n">{{ s.users_without_mfa }}</div><div class="l">Sans MFA</div></div>
    <div class="card {{ 'warn' if s.stale_users else '' }}">
      <div class="n">{{ s.stale_users }}</div><div class="l">Comptes dormants (&gt;90j)</div></div>
    <div class="card {{ 'warn' if s.unlicensed_enabled_members else '' }}">
      <div class="n">{{ s.unlicensed_enabled_members }}</div><div class="l">Actifs sans licence</div></div>
  </div>

  <h2>Licences</h2>
  <table>
    <thead><tr><th>SKU</th><th>Consommees</th><th>Total</th><th>Disponibles</th><th>Utilisation</th></tr></thead>
    <tbody>
    {% for lic in s.licenses %}
      <tr>
        <td>{{ lic.skuPartNumber }}</td>
        <td>{{ lic.consumed }}</td>
        <td>{{ lic.total }}</td>
        <td>{{ lic.available }}</td>
        <td>
          <div class="bar"><span style="width: {{ lic.utilization }}%"></span></div>
          <small>{{ lic.utilization }}%</small>
        </td>
      </tr>
    {% endfor %}
    </tbody>
  </table>

  <h2>Utilisateurs</h2>
  <table>
    <thead><tr><th>Nom</th><th>UPN</th><th>Etat</th><th>Type</th><th>Licences</th>
      <th>MFA</th><th>Derniere connexion</th></tr></thead>
    <tbody>
    {% for u in users %}
      <tr>
        <td>{{ u.displayName }}</td>
        <td>{{ u.userPrincipalName }}</td>
        <td>{% if u.accountEnabled %}<span class="pill on">Actif</span>
            {% else %}<span class="pill off">Desactive</span>{% endif %}</td>
        <td>{% if u.userType == "Guest" %}<span class="pill guest">Invite</span>
            {% else %}Membre{% endif %}</td>
        <td>{{ (u.assignedLicenses | join(", ")) or "&mdash;" | safe }}</td>
        <td>{% if u.mfaRegistered %}<span class="pill on">Oui</span>
            {% else %}<span class="pill off">Non</span>{% endif %}</td>
        <td>{{ u.lastSignInDateTime or "&mdash;" | safe }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>

  <h2>Groupes</h2>
  <table>
    <thead><tr><th>Nom</th><th>Type</th><th>Membres</th></tr></thead>
    <tbody>
    {% for g in groups %}
      <tr>
        <td>{{ g.displayName }}</td>
        <td>{% if "Unified" in (g.groupTypes or []) %}Microsoft 365
            {% elif g.securityEnabled %}Securite{% else %}Distribution{% endif %}</td>
        <td>{{ g.membersCount }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
</main>
<footer>Genere par m365-reports v{{ version }}</footer>
</body>
</html>
"""


def render_html(data: dict[str, Any], summary: dict[str, Any], *, source: str = "sample") -> str:
    """Render the HTML audit report."""
    from . import __version__

    env = Environment(autoescape=select_autoescape(["html", "xml"]))
    template = env.from_string(_HTML_TEMPLATE)
    return template.render(
        org=data.get("organization", {}),
        s=summary,
        users=data.get("users", []),
        groups=data.get("groups", []),
        source=source,
        version=__version__,
        generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    )


def write_reports(
    data: dict[str, Any],
    output_dir: str | Path,
    *,
    source: str = "sample",
) -> dict[str, Path]:
    """Write HTML, CSV and JSON deliverables to ``output_dir``.

    Returns a mapping of deliverable name to the written path.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    summary = compute_summary(data)

    html_path = out / "report.html"
    html_path.write_text(render_html(data, summary, source=source), encoding="utf-8")

    summary_path = out / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    users_path = out / "users.csv"
    fields = [
        "displayName",
        "userPrincipalName",
        "accountEnabled",
        "userType",
        "assignedLicenses",
        "mfaRegistered",
        "lastSignInDateTime",
    ]
    with users_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for user in data.get("users", []):
            row = {k: user.get(k, "") for k in fields}
            row["assignedLicenses"] = ";".join(user.get("assignedLicenses", []))
            writer.writerow(row)

    return {"html": html_path, "summary": summary_path, "users_csv": users_path}

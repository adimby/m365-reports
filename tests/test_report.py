from datetime import datetime, timezone

from m365_reports import sample_data
from m365_reports.collectors import collect
from m365_reports.report import compute_summary, render_html, write_reports


def test_sample_source_matches_sample_data():
    assert collect("sample") == sample_data.sample_tenant()


def test_compute_summary_counts():
    data = sample_data.sample_tenant()
    # Freeze "now" so stale-account detection is deterministic.
    summary = compute_summary(data, now=datetime(2026, 8, 13, tzinfo=timezone.utc))

    assert summary["total_users"] == 6
    assert summary["guest_users"] == 1
    assert summary["member_users"] == 5
    assert summary["enabled_users"] == 5
    assert summary["disabled_users"] == 1
    assert summary["licensed_users"] == 4
    # Chloe and David are enabled members without MFA.
    assert summary["users_without_mfa"] == 2
    # David is an enabled member without a license.
    assert summary["unlicensed_enabled_members"] == 1
    # Chloe (May), Emma (last year) and the Fabrikam guest (March) have not
    # signed in for >90 days.
    assert summary["stale_users"] == 3


def test_license_utilization():
    data = sample_data.sample_tenant()
    summary = compute_summary(data)
    e5 = next(l for l in summary["licenses"] if l["skuPartNumber"] == "ENTERPRISEPACK")
    assert e5["consumed"] == 3
    assert e5["total"] == 5
    assert e5["available"] == 2
    assert e5["utilization"] == 60.0


def test_render_html_contains_key_sections():
    data = sample_data.sample_tenant()
    summary = compute_summary(data)
    html = render_html(data, summary)
    assert "Audit Microsoft 365" in html
    assert "Contoso (Sample Tenant)" in html
    assert "alice.martin@contoso.com" in html
    assert "ENTERPRISEPACK" in html


def test_write_reports_creates_files(tmp_path):
    data = sample_data.sample_tenant()
    paths = write_reports(data, tmp_path)
    for key in ("html", "summary", "users_csv"):
        assert paths[key].exists()
        assert paths[key].stat().st_size > 0
    csv_text = paths["users_csv"].read_text(encoding="utf-8")
    assert "userPrincipalName" in csv_text
    assert "alice.martin@contoso.com" in csv_text


def test_unknown_source_raises():
    import pytest

    with pytest.raises(ValueError):
        collect("nope")

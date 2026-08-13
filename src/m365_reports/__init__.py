"""m365-reports: audit and reporting for Microsoft 365 tenants.

The package intentionally separates the data model from the transport layer:

* ``collectors`` / ``sample_data`` produce a plain-dict tenant snapshot;
* ``report`` turns that snapshot into HTML / CSV / JSON deliverables;
* ``graph_client`` fetches a live snapshot from Microsoft Graph when
  credentials are supplied.

This makes the report generation fully testable offline, without any tenant
credentials or network access.
"""

__version__ = "0.1.0"

__all__ = ["__version__"]

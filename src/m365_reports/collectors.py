"""Choose a tenant-snapshot source (sample vs live)."""

from __future__ import annotations

from typing import Any

from . import sample_data


def collect(source: str = "sample") -> dict[str, Any]:
    """Return a tenant snapshot in the internal data model.

    ``source`` is either ``"sample"`` (bundled synthetic data, offline) or
    ``"live"`` (Microsoft Graph via client credentials).
    """
    if source == "sample":
        return sample_data.sample_tenant()
    if source == "live":
        from . import graph_client

        return graph_client.collect_live()
    raise ValueError(f"Unknown source: {source!r} (expected 'sample' or 'live')")

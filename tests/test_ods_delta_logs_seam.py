"""The seam names ONE read for the Delta Lake commit logs a data-file profile run replayed, and its shape is pinned.

fs_layout_signals counts a Delta table's parts as its commit log holds them. The profile run opens the commit files and
keeps the counts with its own record; the seam says how a step asks for them, for one walk. The implementation is RE's
(`trellis_analytics_re.ods.OdsReader`).
"""
import inspect

from trellis_analytics.readers import ODS_READS, OdsRead


def test_the_delta_logs_read_is_on_the_seam():
    assert "filesystem_delta_logs" in ODS_READS


def test_its_shape_is_slug_and_walk_run_id_only():
    sig = inspect.signature(OdsRead.filesystem_delta_logs)
    assert list(sig.parameters) == ["self", "slug", "walk_run_id"]
    assert all(p.default is inspect.Parameter.empty for n, p in sig.parameters.items() if n != "self")


def test_it_says_counts_only():
    doc = inspect.getdoc(OdsRead.filesystem_delta_logs) or ""
    assert "no path" in doc and "Counts" in doc

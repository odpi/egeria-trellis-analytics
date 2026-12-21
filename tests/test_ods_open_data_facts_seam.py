"""The seam names ONE read for what a host holds about an open dataset, and its shape is pinned.

A step about open data reads the stored record, profile and results through it, never the portal and never the data's
rows; the implementation is the host's (Resource Explorer's `trellis_analytics_re.ods.OdsReader`)."""
import inspect

from trellis_analytics.readers import ODS_READS, OdsRead


def test_the_open_data_read_is_on_the_seam_and_last():
    assert ODS_READS[-1] == "open_data_facts"


def test_it_takes_the_slug_and_names_a_dict():
    sig = inspect.signature(OdsRead.open_data_facts)
    assert list(sig.parameters) == ["self", "slug"] and sig.return_annotation in (dict, "dict")


def test_its_docstring_names_the_keys_and_says_no_rows_and_no_portal_call():
    doc = inspect.getdoc(OdsRead.open_data_facts) or ""
    for word in ('"found"', '"record"', '"profile"', '"results"', '"stated"', "`scope_facts`"):
        assert word in doc, word
    assert "never rows" in doc and "no portal call" in doc


def test_a_reader_without_it_does_not_meet_the_protocol():
    class Old:
        pass

    for name in ODS_READS:
        if name != "open_data_facts":
            setattr(Old, name, lambda self, *a, **k: None)
    assert not isinstance(Old(), OdsRead)
    Old.open_data_facts = lambda self, slug: {}
    assert isinstance(Old(), OdsRead)

"""The seam names ONE read for the host's own layout profile folders, and its shape is pinned.

fs_layout_conformance runs the layout profiles a file system's owner chose; some of them live in a folder the host is
configured with (Resource Explorer: `layout.profiles_dir`). The step asks the host for the folders rather than reading
the environment. The implementation is RE's (`trellis_analytics_re.ods.OdsReader`).
"""
import inspect

from trellis_analytics.readers import ODS_READS, OdsRead


def test_the_layout_profile_dirs_read_is_on_the_seam_after_the_delta_logs():
    assert "layout_profile_dirs" in ODS_READS
    assert ODS_READS.index("layout_profile_dirs") == ODS_READS.index("filesystem_delta_logs") + 1


def test_it_takes_no_arguments_and_names_a_list_of_strings():
    sig = inspect.signature(OdsRead.layout_profile_dirs)
    assert list(sig.parameters) == ["self"]
    assert sig.return_annotation in (list[str], "list[str]")


def test_its_docstring_says_it_is_not_a_registry_read():
    doc = inspect.getdoc(OdsRead.layout_profile_dirs) or ""
    assert "Not a registry read" in doc and "[]" in doc


def test_a_reader_without_it_does_not_meet_the_protocol():
    class Old:
        pass

    for name in ODS_READS:
        if name != "layout_profile_dirs":
            setattr(Old, name, lambda self, *a, **k: None)
    assert not isinstance(Old(), OdsRead)
    Old.layout_profile_dirs = lambda self: []
    assert isinstance(Old(), OdsRead)

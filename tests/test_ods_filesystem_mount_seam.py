"""The seam names ONE read for the kind of mount a file system's walk read, and its shape is pinned.

fs_activity's access times and fs_permissions' owners and modes are the mount's, not the files', on an SMB or NFS
mount. The steps ask the host what mount the walk read rather than guessing; the implementation is RE's
(`trellis_analytics_re.ods.OdsReader`), which reads the walk's own record first.
"""
import inspect

from trellis_analytics.readers import ODS_READS, OdsRead


def test_the_mount_read_is_on_the_seam_and_last():
    assert "filesystem_mount" in ODS_READS
    assert ODS_READS[ODS_READS.index("filesystem_mount") + 1:] == ("open_data_facts",)


def test_it_takes_the_slug_and_an_optional_walk_run_and_names_a_dict():
    sig = inspect.signature(OdsRead.filesystem_mount)
    assert list(sig.parameters) == ["self", "slug", "run_id"]
    assert sig.parameters["run_id"].default == ""
    assert sig.return_annotation in (dict, "dict")


def test_its_docstring_names_the_kinds_the_sources_and_no_server():
    doc = inspect.getdoc(OdsRead.filesystem_mount) or ""
    for word in ('"network"', '"local"', '"unknown"', '"not_recorded"', '"walk"', '"file_system"', '"registration"'):
        assert word in doc, word
    assert "never a server, share or path" in doc


def test_a_reader_without_it_does_not_meet_the_protocol():
    class Old:
        pass

    for name in ODS_READS:
        if name != "filesystem_mount":
            setattr(Old, name, lambda self, *a, **k: None)
    assert not isinstance(Old(), OdsRead)
    Old.filesystem_mount = lambda self, slug, run_id="": {}
    assert isinstance(Old(), OdsRead)

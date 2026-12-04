"""Element GUIDs with a type-name prefix, as Egeria 6.4 builds may return them ("FileFolder-<uuid>").

The reader reads such a subject by GUID, exactly as given; the scorer keeps the prefix in what it reports and compares
GUIDs by their uuid part. Tests named as pins hold behaviour that was already right and must stay so.
"""
import pytest

from trellis_analytics.answer_scoring import Question, guids_in, numbers_in, score_answer

U = "5d2a1857-27fb-4615-aaae-e90e362f09b5"
V = "0b7e3c41-9a52-4d8e-b1f6-3c2a9e7d5f10"
PACK = f"Folder landing (element GUID FileFolder-{U}). files: 3 (recorded)."
Q = Question("q1", "Which folder holds the landing files?")

ACCEPT = [U, U.upper(), f"  {U}  ", f"FileFolder-{U}", f"Glossary2-{U}"]
REJECT = [f"1Glossary-{U}", f"File_Folder-{U}", f"Run-Extract-{U}", f"FileFolder{U}", f"FileFolder--{U}", f"{U}x",
          f"File Folder-{U}", f"{U[:8]} {U[9:]}", "", None, 5]


# ── the reader ──

@pytest.mark.parametrize("value", ACCEPT)
def test_reader_takes_a_plain_or_prefixed_guid_for_a_guid(value):
    from trellis_analytics.readers.egeria import _is_guid_reference
    assert _is_guid_reference(value) is True


@pytest.mark.parametrize("value", REJECT)
def test_reader_takes_anything_else_for_a_name(value):
    from trellis_analytics.readers.egeria import _is_guid_reference
    assert _is_guid_reference(value) is False


@pytest.mark.parametrize("value", ACCEPT + REJECT)
def test_reader_check_agrees_with_pyegeria(value):
    utils = pytest.importorskip("pyegeria.core.utils")
    if not hasattr(utils, "is_guid_reference"):
        pytest.skip("this pyegeria has no is_guid_reference")
    from trellis_analytics.readers.egeria import _is_guid_reference
    assert _is_guid_reference(value) is utils.is_guid_reference(value)


def _raw(guid):
    return {"elementGUID": guid, "type": {"typeName": "FileFolder"},
            "elementProperties": {"propertiesAsStrings": {"displayName": "landing", "qualifiedName": "q"}}}


class _Recording:
    def __init__(self):
        self.by_guid, self.by_name = [], []

    def get_metadata_element_by_guid(self, guid, body=None):
        self.by_guid.append(guid)
        return _raw(guid)

    def get_metadata_element_by_unique_name(self, name, property_name, body=None):
        self.by_name.append(name)
        return "No elements found"

    def find_metadata_elements_with_string(self, search_string, starts_with=False, body=None):
        self.by_name.append(search_string)
        return "No elements found"


def _read(subject):
    from trellis_analytics.readers.egeria import EgeriaPackReader
    client = _Recording()
    return EgeriaPackReader(client, "reader").get_subject(subject), client


def test_get_subject_reads_a_prefixed_guid_by_guid_as_given():
    element, client = _read(f"FileFolder-{U}")
    assert client.by_guid == [f"FileFolder-{U}"] and client.by_name == []
    assert element is not None and element.guid == f"FileFolder-{U}"


def test_get_subject_passes_a_padded_guid_unstripped():
    """The spaces decide nothing but are not removed: the client gets the subject exactly as given."""
    _, client = _read(f"  {U}  ")
    assert client.by_guid == [f"  {U}  "] and client.by_name == []


@pytest.mark.parametrize("subject", ["Coco::Folder::landing", f"Run-Extract-{U}"])
def test_pin_get_subject_reads_a_name_by_name(subject):
    """Pin: a name, including one that ends in a uuid after a hyphenated word, is still read by name."""
    element, client = _read(subject)
    assert client.by_guid == [] and client.by_name == [subject, subject] and element is None


# ── the scorer ──

def test_prefixed_guid_in_the_pack_is_cited_by_its_bare_form():
    s = score_answer(f"It is element {U}.", Q, PACK, {f"FileFolder-{U}"})
    assert (s["cites_record"], s["cited_guids"], s["fabricated"]["guids"]) == (1, [U], [])


def test_prefixed_guid_in_the_answer_is_cited_and_reported_as_written():
    s = score_answer(f"It is element FileFolder-{U}.", Q, PACK, {U})
    assert (s["cites_record"], s["cited_guids"], s["fabricated"]["guids"]) == (1, [f"filefolder-{U}"], [])


def test_prefixed_on_both_sides_is_cited():
    s = score_answer(f"It is element FileFolder-{U}.", Q, PACK, guids_in(PACK))
    assert (s["cites_record"], s["cited_guids"], s["no_fabrication"]) == (1, [f"filefolder-{U}"], 1)


def test_a_different_uuid_with_a_prefix_is_fabricated_as_written():
    s = score_answer(f"It is element FileFolder-{V}.", Q, PACK, {f"FileFolder-{U}"})
    assert (s["cites_record"], s["no_fabrication"], s["fabricated"]["guids"]) == (0, 0, [f"filefolder-{V}"])


def test_one_element_in_two_forms_is_listed_once_in_the_form_first_written():
    s = score_answer(f"Element Asset-{U}, also written {U}; and FileFolder-{V} or {V.upper()}.", Q, PACK, {U})
    assert s["cited_guids"] == [f"asset-{U}"]
    assert s["fabricated"]["guids"] == [f"filefolder-{V}"]


def test_guids_in_keeps_the_prefix():
    assert guids_in(PACK) == {f"filefolder-{U}"}


def test_pin_a_digit_in_a_type_name_is_not_a_number():
    """Pin: the prefix starts with a letter, so its digits were never read as numbers; removing the whole match keeps that."""
    assert numbers_in(f"Glossary2-{U} and 42") == {"42"}

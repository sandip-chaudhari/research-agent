import pymupdf

from search_docs import build_index, search_docs
from tests.fake_store import fake_store

BODY = ("Domain randomization varies friction, mass and lighting during training so the policy "
        "does not overfit to one simulator. ")


def write_paper(path):
    """A two-page paper: headings in 14 pt, body in 10 pt, like most conference PDFs."""
    pdf = pymupdf.open()
    for heading in ("1 Introduction", "2 Method"):
        page = pdf.new_page()
        page.insert_text((72, 72), heading, fontsize=14)
        page.insert_textbox(pymupdf.Rect(72, 90, 520, 760), BODY * 6, fontsize=10)
    pdf.save(path)


def test_a_passage_names_its_file_pages_and_section(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    write_paper(str(docs / "paper.pdf"))
    store = fake_store(tmp_path)
    build_index(store, str(docs))

    result = search_docs("domain randomization friction", store=store)

    assert 'paper.pdf, pages 1-2, section "1 Introduction"' in result
    assert "Domain randomization varies friction, mass and lighting" in result


def test_an_empty_index_says_nothing_was_found(tmp_path):
    assert search_docs("anything", store=fake_store(tmp_path)) == "No passages found."

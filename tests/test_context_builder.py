import asyncio

from app.services.context_builder import build_llm_context


def build(rows, **kwargs):
    return asyncio.run(build_llm_context(rows, **kwargs))


def rows(count, title="Paper {}"):
    return [{"title": title.format(i), "chunk_text": "x" * 4000} for i in range(count)]


def test_every_paper_is_in_the_context():
    for count in (1, 4, 8, 12, 20):
        context = build(rows(count, title="Paper {} " + "long title " * 30))
        assert context.count("Paper: ") == count
        assert all(f"Paper: Paper {i} " in context for i in range(count))


def test_context_stays_within_the_limit():
    for count in (1, 8, 12, 20, 50):
        assert len(build(rows(count))) <= 6000


def test_few_chunks_keep_700_characters_each():
    assert build(rows(5)).count("x") == 5 * 700


def test_missing_title_and_no_rows():
    assert build([{"title": None, "chunk_text": "text"}]) == "Paper: Unknown Paper\ntext\n"
    assert build([]) == ""

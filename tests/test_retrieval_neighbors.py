import json

from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.test import TestModel
from app.agent import agent

from app.retrieval import add_neighbor_pages


def page(document_id, number):
    return {"page_id": f"{document_id}-p{number:03d}", "document_id": document_id,
            "page": number, "title": f"{document_id} p.{number}", "content": "本文"}


PAGES = [page("lec01-main", n) for n in (1, 2, 3)] + [page("lec02-main", n) for n in (1, 2, 3)]


def ids(results):
    return [result["page_id"] for result in results]


def test_adds_previous_and_next_page():
    results = add_neighbor_pages([PAGES[1]], PAGES, window=1)
    assert set(ids(results)) == {"lec01-main-p001", "lec01-main-p002", "lec01-main-p003"}


def test_does_not_cross_into_another_document():
    results = add_neighbor_pages([PAGES[2]], PAGES, window=1)  # lec01の最後のページ
    assert set(ids(results)) == {"lec01-main-p002", "lec01-main-p003"}


def test_first_page_has_no_previous_page():
    results = add_neighbor_pages([PAGES[3]], PAGES, window=1)  # lec02の最初のページ
    assert set(ids(results)) == {"lec02-main-p001", "lec02-main-p002"}


def test_no_duplicates_when_hits_are_adjacent():
    results = add_neighbor_pages([PAGES[1], PAGES[2]], PAGES, window=1)
    assert len(ids(results)) == len(set(ids(results)))
    assert set(ids(results)) == {"lec01-main-p001", "lec01-main-p002", "lec01-main-p003"}


def test_hits_keep_rank_and_are_labeled_hit():
    results = add_neighbor_pages([PAGES[4], PAGES[1]], PAGES, window=1)
    hits = [result["page_id"] for result in results if result["via"] == "hit"]
    assert hits == ["lec02-main-p002", "lec01-main-p002"]


def test_neighbor_records_where_it_came_from():
    results = add_neighbor_pages([PAGES[1]], PAGES, window=1)
    vias = {result["page_id"]: result["via"] for result in results}
    assert vias["lec01-main-p001"] == "neighbor of lec01-main-p002"


def test_window_zero_returns_only_hits():
    assert ids(add_neighbor_pages([PAGES[1]], PAGES, window=0)) == ["lec01-main-p002"]


def test_neighbor_pages_reach_the_model(monkeypatch):
    hit = {"page_id": "lec02-main-p052", "lecture": 2, "page": 52, "content": "元の重みは固定"}
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [hit])
    monkeypatch.setattr("app.config.RAG_NEIGHBOR_PAGES", 1)
    model = TestModel(call_tools=["search_materials"])
    with agent.override(model=model):
        result = agent.run_sync("LoRAとは？")
    returns = [p for m in result.all_messages() for p in m.parts if isinstance(p, ToolReturnPart)]
    results = json.loads(returns[0].content)["results"]
    assert [r["page_id"] for r in results] == ["lec02-main-p052", "lec02-main-p051", "lec02-main-p053"]
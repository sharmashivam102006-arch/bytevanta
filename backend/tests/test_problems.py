"""Problem catalogue tests: list filters/pagination/sorting, detail,
and the hidden-test-case guarantee."""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.problem import Problem


def test_list_returns_all_published(client: TestClient, seeded) -> None:
    response = client.get("/api/v1/problems")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 20
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["total_pages"] == 1
    assert len(body["items"]) == 20
    item = body["items"][0]
    # Summary shape: no description, no test cases, no examples.
    assert set(item) == {
        "id",
        "slug",
        "title",
        "difficulty",
        "topics",
        "time_limit_ms",
        "memory_limit_mb",
        "created_at",
    }
    assert isinstance(item["topics"], list)


def test_list_excludes_unpublished(
    client: TestClient, seeded, db_session: Session
) -> None:
    draft = Problem(
        title="Draft Problem",
        slug="draft-problem",
        description="Not published yet.",
        difficulty="Easy",
        examples=[],
        is_published=False,
    )
    db_session.add(draft)
    db_session.commit()
    body = client.get("/api/v1/problems").json()
    assert body["total"] == 20
    assert all(i["slug"] != "draft-problem" for i in body["items"])


def test_list_pagination(client: TestClient, seeded) -> None:
    page1 = client.get("/api/v1/problems?page=1&page_size=5").json()
    page2 = client.get("/api/v1/problems?page=2&page_size=5").json()
    assert page1["total"] == 20
    assert page1["total_pages"] == 4
    assert len(page1["items"]) == 5
    assert len(page2["items"]) == 5
    slugs1 = {i["slug"] for i in page1["items"]}
    slugs2 = {i["slug"] for i in page2["items"]}
    assert not slugs1 & slugs2  # no overlap between pages


def test_list_pagination_validation(client: TestClient, seeded) -> None:
    assert client.get("/api/v1/problems?page=0").status_code == 422
    assert client.get("/api/v1/problems?page_size=0").status_code == 422
    assert client.get("/api/v1/problems?page_size=51").status_code == 422


def test_list_difficulty_filter_case_insensitive(
    client: TestClient, seeded
) -> None:
    assert client.get("/api/v1/problems?difficulty=easy").json()["total"] == 7
    assert client.get("/api/v1/problems?difficulty=EASY").json()["total"] == 7
    assert client.get("/api/v1/problems?difficulty=Medium").json()["total"] == 8
    assert client.get("/api/v1/problems?difficulty=hard").json()["total"] == 5
    assert client.get("/api/v1/problems?difficulty=bogus").status_code == 422


def test_list_topic_filter_by_slug_and_name(
    client: TestClient, seeded
) -> None:
    # Arrays: Sum of Two, Best Day to Trade, Merge Two Sorted Lists,
    # Product Except Self, Trapping Rain Water.
    assert client.get("/api/v1/problems?topic=arrays").json()["total"] == 5
    # Topic by display name, case-insensitive: Dynamic Programming.
    assert (
        client.get("/api/v1/problems?topic=dynamic%20programming").json()["total"]
        == 3
    )
    assert client.get("/api/v1/problems?topic=nosuchtopic").json()["total"] == 0


def test_list_search_case_insensitive(client: TestClient, seeded) -> None:
    assert client.get("/api/v1/problems?search=water").json()["total"] == 1
    assert client.get("/api/v1/problems?search=ARRAY").json()["total"] == 2
    assert client.get("/api/v1/problems?search=zzz-no-match").json()["total"] == 0


def test_list_sort_by_difficulty_orders_easy_medium_hard(
    client: TestClient, seeded
) -> None:
    body = client.get(
        "/api/v1/problems?sort_by=difficulty&sort_order=asc&page_size=50"
    ).json()
    difficulties = [i["difficulty"] for i in body["items"]]
    assert difficulties == (
        ["Easy"] * 7 + ["Medium"] * 8 + ["Hard"] * 5
    )


def test_list_sort_by_title_desc(client: TestClient, seeded) -> None:
    body = client.get(
        "/api/v1/problems?sort_by=title&sort_order=desc&page_size=50"
    ).json()
    titles = [i["title"] for i in body["items"]]
    assert titles == sorted(titles, reverse=True)


def test_list_invalid_sort_params(client: TestClient, seeded) -> None:
    assert client.get("/api/v1/problems?sort_by=bogus").status_code == 422
    assert client.get("/api/v1/problems?sort_order=bogus").status_code == 422


def test_detail_returns_samples_only(client: TestClient, seeded) -> None:
    response = client.get("/api/v1/problems/sum-of-two-indices")
    assert response.status_code == 200
    body = response.json()
    assert body["slug"] == "sum-of-two-indices"
    assert body["title"] == "Sum of Two (indices)"
    assert body["difficulty"] == "Easy"
    assert set(body["topics"]) == {"Arrays", "Hashing"}
    assert len(body["examples"]) == 3
    assert body["examples"][0]["input"] == "4\n2 7 11 15\n9"
    assert body["examples"][0]["output"] == "0 1"
    assert "test_cases" not in body
    assert "password_hash" not in body


def test_detail_unknown_slug_404(client: TestClient, seeded) -> None:
    response = client.get("/api/v1/problems/no-such-problem")
    assert response.status_code == 404


def test_detail_unpublished_404(
    client: TestClient, seeded, db_session: Session
) -> None:
    draft = Problem(
        title="Draft Problem",
        slug="draft-problem",
        description="Not published yet.",
        difficulty="Easy",
        examples=[],
        is_published=False,
    )
    db_session.add(draft)
    db_session.commit()
    assert client.get("/api/v1/problems/draft-problem").status_code == 404


def test_detail_never_leaks_hidden_test_cases(
    client: TestClient, seeded, db_session: Session
) -> None:
    # The word-ladder hidden case input contains distractor words
    # (e.g. "xxx") that appear nowhere in the public statement.
    response = client.get("/api/v1/problems/word-ladder-length")
    assert response.status_code == 200
    assert "xxx" not in response.text
    # The sum-of-two hidden performance case answers "98 99" — that
    # string must not appear in the public detail either.
    response = client.get("/api/v1/problems/sum-of-two-indices")
    assert "98 99" not in response.text
    # Belt and braces: no hidden input string from the DB appears in
    # any detail response.
    from app.models.test_case import TestCase

    hidden_inputs = db_session.scalars(
        select(TestCase.input_data).where(TestCase.is_hidden.is_(True))
    ).all()
    for slug in ("sum-of-two-indices", "word-ladder-length", "edit-distance"):
        text = client.get(f"/api/v1/problems/{slug}").text
        for hidden in hidden_inputs:
            # Skip trivially short inputs that could coincide by chance.
            if len(hidden) >= 12:
                assert hidden not in text

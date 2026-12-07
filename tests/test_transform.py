from datetime import UTC, date, datetime

from hub_insights.transform import to_rows

TODAY = date(2026, 12, 7)


def test_to_rows_normalizes(page1):
    models, snapshots = to_rows(page1, TODAY)
    assert len(models) == len(snapshots) == len(page1)
    assert models[0].model_id == page1[0]["id"]
    assert isinstance(models[0].created_at, datetime)
    assert models[0].created_at.tzinfo is not None
    assert [s.rank for s in snapshots] == [1, 2, 3]
    assert all(s.snapshot_date == TODAY for s in snapshots)


def test_to_rows_handles_missing_fields_and_duplicates():
    raw = [
        {"id": "org/a", "createdAt": "2024-01-01T00:00:00.000Z"},
        {"id": "org/a", "downloads": 5},  # duplicado -> ignorado
        {"downloads": 3},  # sin id -> ignorado
        {"modelId": "solo-nombre", "downloads": 7, "likes": 1},
    ]
    models, snapshots = to_rows(raw, TODAY)
    assert [m.model_id for m in models] == ["org/a", "solo-nombre"]
    assert models[0].author == "org"
    assert models[0].created_at == datetime(2024, 1, 1, tzinfo=UTC)
    assert models[1].author is None and models[1].pipeline_tag is None
    assert [(s.downloads, s.likes, s.rank) for s in snapshots] == [(0, 0, 1), (7, 1, 2)]

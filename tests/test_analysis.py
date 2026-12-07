import pandas as pd

from hub_insights import analysis


def test_load_snapshots_falls_back_to_sample():
    df = analysis.load_snapshots()
    assert df.attrs["source"] == "sample"
    assert len(df) > 100
    assert df["pipeline_tag"].notna().all()


def test_kpis_on_sample():
    df = analysis.load_snapshots()
    s = analysis.summary(df)
    assert s["snapshots"] == 1 and s["models"] == len(df)
    top = analysis.top_models(df, n=5)
    assert top["downloads"].is_monotonic_decreasing
    by_task = analysis.aggregate_by(df, "pipeline_tag")
    assert by_task["models"].sum() == len(df)
    assert analysis.growth(df).empty  # solo hay una foto


def test_growth_between_two_snapshots():
    base = {"author": "o", "pipeline_tag": "t", "library_name": "l"}
    df = pd.DataFrame(
        [
            {
                **base,
                "snapshot_date": "2026-12-01",
                "model_id": "a",
                "rank": 1,
                "downloads": 100,
                "likes": 10,
            },
            {
                **base,
                "snapshot_date": "2026-12-01",
                "model_id": "b",
                "rank": 2,
                "downloads": 50,
                "likes": 5,
            },
            {
                **base,
                "snapshot_date": "2026-12-02",
                "model_id": "a",
                "rank": 2,
                "downloads": 90,
                "likes": 11,
            },
            {
                **base,
                "snapshot_date": "2026-12-02",
                "model_id": "b",
                "rank": 1,
                "downloads": 120,
                "likes": 9,
            },
        ]
    )
    df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])
    g = analysis.growth(df).set_index("model_id")
    assert g.loc["b", "downloads_delta"] == 70
    assert g.loc["b", "rank_change"] == 1
    assert g.loc["a", "likes_delta"] == 1

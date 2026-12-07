import pytest
import responses

from hub_insights.hf_client import API_URL, HubAPIError, fetch_models

NEXT_URL = f"{API_URL}?sort=downloads&direction=-1&limit=3&cursor=abc"


@responses.activate
def test_follows_pagination_until_limit(page1, page2):
    responses.get(API_URL, json=page1, headers={"Link": f'<{NEXT_URL}>; rel="next"'})
    responses.get(NEXT_URL, json=page2)

    models = fetch_models(limit=4, page_size=3)

    assert [m["id"] for m in models] == [m["id"] for m in (page1 + page2)[:4]]
    assert len(responses.calls) == 2
    first_query = responses.calls[0].request.url
    assert "sort=downloads" in first_query and "expand%5B%5D=likes" in first_query


@responses.activate
def test_stops_when_no_next_page(page1):
    responses.get(API_URL, json=page1)
    assert len(fetch_models(limit=100)) == len(page1)


@responses.activate
def test_retries_on_429(page1):
    responses.get(API_URL, status=429, headers={"Retry-After": "0"})
    responses.get(API_URL, json=page1)
    assert len(fetch_models(limit=3, backoff=0)) == 3
    assert len(responses.calls) == 2


@responses.activate
def test_raises_on_client_error():
    responses.get(API_URL, status=400, json={"error": "bad"})
    with pytest.raises(HubAPIError, match="HTTP 400"):
        fetch_models(limit=3)


@responses.activate
def test_sends_token_only_when_given(page1):
    responses.get(API_URL, json=page1)
    responses.get(API_URL, json=page1)
    fetch_models(limit=3, token="hf_secret")
    fetch_models(limit=3)
    assert responses.calls[0].request.headers["Authorization"] == "Bearer hf_secret"
    assert "Authorization" not in responses.calls[1].request.headers


def test_zero_limit_makes_no_request():
    assert fetch_models(limit=0) == []

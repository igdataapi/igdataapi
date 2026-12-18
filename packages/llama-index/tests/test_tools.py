import httpx
import pytest
import respx
from llama_index.core.tools.tool_spec.base import BaseToolSpec

from llama_index.tools.igdataapi import IgdataapiAuthError, IgdataapiClient, IgdataapiError, IgdataapiToolSpec

BASE = "https://api.igdataapi.com"
CODE = "DAbc123xyz_"
CODE2 = "C9-zY8xW7vU"

#: The tools of the hosted MCP server (docs/03-architecture.md section 8).
MCP_TOOLS = {
    "get_user",
    "get_users",
    "get_user_posts",
    "get_users_posts",
    "get_post",
    "get_posts",
    "get_post_comments",
    "get_balance",
}


def spec(**kwargs):
    return IgdataapiToolSpec("ig_live_test", **kwargs)


def test_it_is_a_tool_spec():
    assert isinstance(spec(), BaseToolSpec)


def test_every_named_function_exists():
    s = spec()
    for name in s.spec_functions:
        assert callable(getattr(s, name)), name


def test_the_tools_are_the_mcp_tools_with_the_same_names():
    tools = spec().to_tool_list()
    assert len(tools) == 8
    assert {t.metadata.name for t in tools} == MCP_TOOLS == set(IgdataapiToolSpec.spec_functions)


def test_every_tool_describes_what_it_costs():
    for tool in spec().to_tool_list():
        text = (tool.metadata.description or "").lower()
        assert "20 credits" in text or "free" in text, tool.metadata.name


def test_the_comments_tool_says_it_is_beta():
    tools = {t.metadata.name: t for t in spec().to_tool_list()}
    assert "beta" in tools["get_post_comments"].metadata.description.lower()


@respx.mock
def test_get_user_puts_an_at_sign_in_the_path_and_lower_cases_the_name():
    route = respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(200, json={"data": {"username": "natgeo"}, "credits_charged": 20})
    )
    assert spec().get_user(" @NatGeo ")["credits_charged"] == 20
    assert dict(route.calls.last.request.url.params) == {}
    assert route.calls.last.request.headers["x-api-key"] == "ig_live_test"
    spec().get_user("natgeo", fresh=True)
    assert dict(route.calls.last.request.url.params) == {"fresh": "true"}


@respx.mock
def test_an_account_named_batch_or_posts_never_hits_a_batch_route():
    one = respx.get(f"{BASE}/v1/users/@batch").mock(return_value=httpx.Response(200, json={"data": {}}))
    posts = respx.get(f"{BASE}/v1/users/@posts/posts").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_user("batch")
    spec().get_user_posts("posts")
    assert one.called and posts.called


@respx.mock
def test_a_bad_username_or_shortcode_comes_back_as_data_and_never_becomes_a_request():
    route = respx.route(method="GET", host="api.igdataapi.com").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    s = spec()
    for bad in ("", "@", " ", "a" * 31, "nat geo", "../me", "a/b", "natgeo?x=1", "nätgeo", "@@natgeo"):
        # An empty entry of a batch is dropped, not refused, so batches test only the others.
        batches = (s.get_users([bad]), s.get_users_posts(["natgeo", bad])) if bad.strip() else ()
        for out in (s.get_user(bad), s.get_user_posts(bad), *batches):
            assert out["error"]["code"] == "bad_request", (bad, out)
    for bad in ("", "abcd", "a" * 65, "..", f"{CODE}/../me", "https://www.instagram.com/natgeo/",
                f"https://evil.example/p/{CODE}/", f"https://www.instagram.com.evil.example/p/{CODE}/"):
        assert s.get_post(bad)["error"]["code"] == "bad_request"
        assert s.get_post_comments(bad)["error"]["code"] == "bad_request"
    assert "not a post" in s.get_posts([CODE, "abc"])["error"]["message"]
    assert route.call_count == 0


@pytest.mark.parametrize(
    "value",
    [
        CODE,
        f" {CODE} ",
        f"https://www.instagram.com/p/{CODE}/",
        f"https://instagram.com/reel/{CODE}/",
        f"https://www.instagram.com/reels/{CODE}/",
        f"https://www.instagram.com/tv/{CODE}/",
        f"http://m.instagram.com/p/{CODE}",
        f"https://www.instagram.com/natgeo/p/{CODE}/",
        f"https://www.instagram.com/p/{CODE}/?img_index=2&igsh=abc",
    ],
)
@respx.mock
def test_get_post_takes_a_shortcode_or_the_address_of_a_post(value):
    route = respx.get(f"{BASE}/v1/posts/{CODE}").mock(
        return_value=httpx.Response(200, json={"data": {"shortcode": CODE}, "credits_charged": 20})
    )
    assert spec().get_post(value)["data"]["shortcode"] == CODE
    assert route.called


@respx.mock
def test_users_batch_sends_one_comma_separated_list_of_usernames():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users(["@NatGeo", " nasa", "instagram"])
    assert dict(route.calls.last.request.url.params) == {"usernames": "natgeo,nasa,instagram"}
    s = spec()
    assert s.get_users([])["error"]["code"] == "bad_request"
    assert s.get_users([f"u{i}" for i in range(101)])["error"]["code"] == "bad_request"
    s.get_users([f"u{i}" for i in range(100)])
    assert route.call_count == 2


@respx.mock
def test_user_posts_sends_the_cursor_and_no_count():
    route = respx.get(f"{BASE}/v1/users/@natgeo/posts").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_user_posts("natgeo")
    assert dict(route.calls.last.request.url.params) == {}
    spec().get_user_posts("@natgeo", cursor="c1", fresh=True)
    assert dict(route.calls.last.request.url.params) == {"cursor": "c1", "fresh": "true"}


@respx.mock
def test_users_posts_batch_takes_at_most_20_accounts():
    route = respx.get(f"{BASE}/v1/users/posts/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users_posts(["@natgeo", " NASA"])
    assert dict(route.calls.last.request.url.params) == {"usernames": "natgeo,nasa"}
    out = spec().get_users_posts([f"u{i}" for i in range(21)])
    assert out["error"]["code"] == "bad_request" and "at most 20" in out["error"]["message"]
    assert route.call_count == 1


@respx.mock
def test_posts_batch_turns_addresses_into_shortcodes():
    route = respx.get(f"{BASE}/v1/posts/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_posts([CODE, f"https://www.instagram.com/reel/{CODE2}/?igsh=x"])
    assert dict(route.calls.last.request.url.params) == {"shortcodes": f"{CODE},{CODE2}"}
    assert spec().get_posts([f"code{i}x" for i in range(101)])["error"]["code"] == "bad_request"
    assert route.call_count == 1


@respx.mock
def test_comments_read_the_route_of_the_post_with_no_cursor():
    route = respx.get(f"{BASE}/v1/posts/{CODE}/comments").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "1", "text": "wow"}]})
    )
    assert spec().get_post_comments(f"https://www.instagram.com/p/{CODE}/")["data"][0]["text"] == "wow"
    assert dict(route.calls.last.request.url.params) == {}


@respx.mock
def test_no_credits_comes_back_as_data_so_the_model_can_stop():
    respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(402, json={"error": {"code": "no_credits", "message": "balance is zero"}})
    )
    assert spec().get_user("natgeo")["error"]["code"] == "no_credits"


@respx.mock
def test_not_found_comes_back_as_data_with_its_reason():
    respx.get(f"{BASE}/v1/posts/{CODE}").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found", "reason": "unavailable"}})
    )
    assert spec().get_post(CODE)["error"]["reason"] == "unavailable"


@respx.mock
def test_a_bad_key_raises_because_no_model_can_repair_it():
    respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(401, json={"error": {"code": "invalid_key", "message": "unknown key"}})
    )
    with pytest.raises(IgdataapiAuthError):
        spec().get_user("natgeo")


@respx.mock
def test_a_rate_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(429, json={"error": {"code": "rate_limited"}})
    )
    with pytest.raises(IgdataapiError):
        spec().get_user("natgeo")


@respx.mock
def test_an_upstream_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/posts/{CODE}").mock(
        return_value=httpx.Response(503, json={"error": {"code": "upstream_rate_limited"}})
    )
    with pytest.raises(IgdataapiError) as caught:
        spec().get_post(CODE)
    assert caught.value.status == 503


def test_a_missing_key_is_reported_before_any_request(monkeypatch):
    monkeypatch.delenv("IGDATAAPI_KEY", raising=False)
    with pytest.raises(IgdataapiAuthError, match="IGDATAAPI_KEY"):
        IgdataapiToolSpec()


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("IGDATAAPI_KEY", "ig_live_env")
    assert IgdataapiClient().api_key == "ig_live_env"


@respx.mock
def test_balance_reads_me():
    route = respx.get(f"{BASE}/v1/me").mock(return_value=httpx.Response(200, json={"balance": 980}))
    assert spec().get_balance()["balance"] == 980
    assert route.called

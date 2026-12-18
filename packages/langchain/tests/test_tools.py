import json

import httpx
import pytest
import respx

from langchain_igdataapi import (
    ALL_TOOLS,
    GetBalance,
    GetPost,
    GetPostComments,
    GetPosts,
    GetUser,
    GetUserPosts,
    GetUsers,
    GetUsersPosts,
    IgdataapiAuthError,
    IgdataapiClient,
    IgdataapiError,
    IgdataapiToolkit,
)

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


def client(**kwargs):
    return IgdataapiClient("ig_live_test", **kwargs)


def test_the_tools_are_the_mcp_tools_with_a_prefix():
    names = {tool(client=client()).name for tool in ALL_TOOLS}
    assert {n.removeprefix("instagram_") for n in names} == MCP_TOOLS
    assert all(n.startswith("instagram_") for n in names)


@respx.mock
def test_get_user_puts_an_at_sign_in_the_path_and_lower_cases_the_name():
    route = respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(200, json={"data": {"username": "natgeo"}, "credits_charged": 20})
    )
    out = GetUser(client=client()).invoke({"username": " @NatGeo "})
    assert route.called
    assert dict(route.calls.last.request.url.params) == {}
    assert route.calls.last.request.headers["x-api-key"] == "ig_live_test"
    assert json.loads(out)["credits_charged"] == 20


@respx.mock
def test_an_account_named_batch_or_posts_never_hits_a_batch_route():
    one = respx.get(f"{BASE}/v1/users/@batch").mock(return_value=httpx.Response(200, json={"data": {}}))
    posts = respx.get(f"{BASE}/v1/users/@posts/posts").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUser(client=client()).invoke({"username": "batch"})
    GetUserPosts(client=client()).invoke({"username": "posts"})
    assert one.called and posts.called


@respx.mock
def test_a_bad_username_or_shortcode_never_becomes_a_request():
    route = respx.route(method="GET", host="api.igdataapi.com").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    for bad in ("", "@", " ", "a" * 31, "nat geo", "../me", "a/b", "natgeo?x=1", "nätgeo", "@@natgeo"):
        with pytest.raises(ValueError, match="not an Instagram username"):
            GetUser(client=client()).invoke({"username": bad})
        with pytest.raises(ValueError, match="not an Instagram username"):
            GetUserPosts(client=client()).invoke({"username": bad})
    for bad in ("", "abcd", "a" * 65, "..", f"{CODE}/../me", "https://www.instagram.com/natgeo/",
                f"https://evil.example/p/{CODE}/", f"https://www.instagram.com.evil.example/p/{CODE}/",
                f"https://www.instagram.com/p/{CODE}/extra/"):
        with pytest.raises(ValueError, match="not a post"):
            GetPost(client=client()).invoke({"shortcode": bad})
        with pytest.raises(ValueError, match="not a post"):
            GetPostComments(client=client()).invoke({"shortcode": bad})
    assert route.call_count == 0


@respx.mock
def test_a_username_of_only_dots_stays_inside_its_segment_behind_the_at_sign():
    route = respx.route(method="GET", host="api.igdataapi.com").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    GetUser(client=client()).invoke({"username": ".."})
    assert route.calls.last.request.url.raw_path == b"/v1/users/@.."


@pytest.mark.parametrize(
    "value",
    [
        CODE,
        f" {CODE} ",
        f"https://www.instagram.com/p/{CODE}/",
        f"https://www.instagram.com/p/{CODE}",
        f"https://instagram.com/reel/{CODE}/",
        f"https://www.instagram.com/reels/{CODE}/",
        f"https://www.instagram.com/tv/{CODE}/",
        f"http://m.instagram.com/p/{CODE}/",
        f"www.instagram.com/p/{CODE}/",
        f"https://www.instagram.com/natgeo/p/{CODE}/",
        f"https://www.instagram.com/natgeo/reel/{CODE}/",
        f"https://www.instagram.com/p/{CODE}/?img_index=2&igsh=abc",
        f"https://www.instagram.com/p/{CODE}/#comments",
        f"HTTPS://WWW.INSTAGRAM.COM/P/{CODE}/",
    ],
)
@respx.mock
def test_get_post_takes_a_shortcode_or_the_address_of_a_post(value):
    route = respx.get(f"{BASE}/v1/posts/{CODE}").mock(
        return_value=httpx.Response(200, json={"data": {"shortcode": CODE}, "credits_charged": 20})
    )
    out = json.loads(GetPost(client=client()).invoke({"shortcode": value}))
    assert route.called
    assert out["data"]["shortcode"] == CODE


@respx.mock
def test_a_shortcode_keeps_its_case():
    route = respx.get(f"{BASE}/v1/posts/{CODE2}").mock(return_value=httpx.Response(200, json={"data": {}}))
    GetPost(client=client()).invoke({"shortcode": CODE2})
    assert route.called


@respx.mock
def test_users_batch_sends_one_comma_separated_list_of_usernames():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUsers(client=client()).invoke({"usernames": ["@NatGeo", " nasa", "instagram"]})
    params = route.calls.last.request.url.params
    assert params["usernames"] == "natgeo,nasa,instagram"
    assert "fresh" not in params
    GetUsers(client=client()).invoke({"usernames": [f"u{i}" for i in range(100)]})
    with pytest.raises(Exception):
        GetUsers(client=client()).invoke({"usernames": []})
    with pytest.raises(Exception):
        GetUsers(client=client()).invoke({"usernames": [f"u{i}" for i in range(101)]})
    with pytest.raises(ValueError, match="at least one"):
        GetUsers(client=client())._call(usernames=["", " "])
    with pytest.raises(ValueError, match="at most 100"):
        GetUsers(client=client())._call(usernames=[f"u{i}" for i in range(101)])
    with pytest.raises(ValueError, match="not an Instagram username"):
        GetUsers(client=client()).invoke({"usernames": ["natgeo", "nat geo"]})
    assert route.call_count == 2


@respx.mock
def test_user_posts_sends_the_cursor_and_no_count():
    route = respx.get(f"{BASE}/v1/users/@natgeo/posts").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    GetUserPosts(client=client()).invoke({"username": "natgeo"})
    assert dict(route.calls.last.request.url.params) == {}
    GetUserPosts(client=client()).invoke({"username": "natgeo", "cursor": "c1", "fresh": True})
    assert dict(route.calls.last.request.url.params) == {"cursor": "c1", "fresh": "true"}
    fields = GetUserPosts.model_fields["args_schema"].default.model_fields
    assert set(fields) == {"username", "cursor", "fresh"}


@respx.mock
def test_users_posts_batch_takes_at_most_20_accounts():
    route = respx.get(f"{BASE}/v1/users/posts/batch").mock(
        return_value=httpx.Response(
            200, json={"data": [{"username": "natgeo", "posts": []}, {"username": "nasa", "posts": []}]}
        )
    )
    out = json.loads(GetUsersPosts(client=client()).invoke({"usernames": ["@natgeo", " NASA"]}))
    assert dict(route.calls.last.request.url.params) == {"usernames": "natgeo,nasa"}
    assert [e["username"] for e in out["data"]] == ["natgeo", "nasa"]
    with pytest.raises(Exception):
        GetUsersPosts(client=client()).invoke({"usernames": [f"u{i}" for i in range(21)]})
    with pytest.raises(ValueError, match="at most 20"):
        GetUsersPosts(client=client())._call(usernames=[f"u{i}" for i in range(21)])
    assert route.call_count == 1


@respx.mock
def test_posts_batch_turns_addresses_into_shortcodes():
    route = respx.get(f"{BASE}/v1/posts/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetPosts(client=client()).invoke(
        {"shortcodes": [CODE, f"https://www.instagram.com/reel/{CODE2}/?igsh=x"], "fresh": True}
    )
    assert dict(route.calls.last.request.url.params) == {"shortcodes": f"{CODE},{CODE2}", "fresh": "true"}
    with pytest.raises(Exception):
        GetPosts(client=client()).invoke({"shortcodes": [f"code{i}x" for i in range(101)]})
    with pytest.raises(ValueError, match="not a post"):
        GetPosts(client=client()).invoke({"shortcodes": [CODE, "abc"]})
    assert route.call_count == 1


@respx.mock
def test_comments_read_the_route_of_the_post_with_no_cursor():
    route = respx.get(f"{BASE}/v1/posts/{CODE}/comments").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "1", "text": "wow"}], "credits_charged": 20})
    )
    out = json.loads(GetPostComments(client=client()).invoke({"shortcode": f"https://www.instagram.com/p/{CODE}/"}))
    assert dict(route.calls.last.request.url.params) == {}
    assert out["data"][0]["text"] == "wow"
    fields = GetPostComments.model_fields["args_schema"].default.model_fields
    assert set(fields) == {"shortcode", "fresh"}
    assert "beta" in GetPostComments(client=client()).description.lower()


@respx.mock
def test_no_credits_comes_back_as_data_so_the_model_can_stop():
    respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(402, json={"error": {"code": "no_credits", "message": "balance is zero"}})
    )
    out = json.loads(GetUser(client=client()).invoke({"username": "natgeo"}))
    assert out["error"]["code"] == "no_credits"


@respx.mock
def test_a_private_account_comes_back_as_data_with_its_reason():
    respx.get(f"{BASE}/v1/users/@someprivate/posts").mock(
        return_value=httpx.Response(
            404, json={"error": {"code": "not_found", "message": "private account", "reason": "private"}}
        )
    )
    out = json.loads(GetUserPosts(client=client()).invoke({"username": "someprivate"}))
    assert out["error"]["reason"] == "private"


@respx.mock
def test_a_bad_key_raises_because_no_model_can_repair_it():
    respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(401, json={"error": {"code": "invalid_key", "message": "unknown key"}})
    )
    with pytest.raises(IgdataapiAuthError) as caught:
        GetUser(client=client()).invoke({"username": "natgeo"})
    assert caught.value.code == "invalid_key"


@respx.mock
def test_a_rate_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/users/@natgeo").mock(
        return_value=httpx.Response(429, json={"error": {"code": "rate_limited", "message": "slow down"}})
    )
    with pytest.raises(IgdataapiError) as caught:
        GetUser(client=client()).invoke({"username": "natgeo"})
    assert caught.value.status == 429


@respx.mock
def test_an_upstream_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/posts/{CODE}").mock(
        return_value=httpx.Response(503, json={"error": {"code": "upstream_rate_limited"}})
    )
    with pytest.raises(IgdataapiError) as caught:
        GetPost(client=client()).invoke({"shortcode": CODE})
    assert caught.value.code == "upstream_rate_limited"


def test_a_missing_key_is_reported_before_any_request(monkeypatch):
    monkeypatch.delenv("IGDATAAPI_KEY", raising=False)
    with pytest.raises(IgdataapiAuthError, match="IGDATAAPI_KEY"):
        IgdataapiClient(None, base_url=BASE)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("IGDATAAPI_KEY", "ig_live_env")
    assert IgdataapiClient().api_key == "ig_live_env"


@respx.mock
def test_balance_takes_no_arguments_and_reads_me():
    route = respx.get(f"{BASE}/v1/me").mock(return_value=httpx.Response(200, json={"balance": 980}))
    out = json.loads(GetBalance(client=client()).invoke({}))
    assert route.called and out["balance"] == 980


@respx.mock
async def test_the_async_path_calls_the_same_url():
    route = respx.get(f"{BASE}/v1/users/@natgeo").mock(return_value=httpx.Response(200, json={"data": {}}))
    await GetUser(client=client()).ainvoke({"username": "natgeo"})
    assert route.called


def test_the_toolkit_offers_every_tool_once():
    tools = IgdataapiToolkit.from_api_key("ig_live_test").get_tools()
    names = [t.name for t in tools]
    assert len(names) == 8
    assert len(set(names)) == 8
    assert "instagram_get_user_posts" in names


def test_include_narrows_the_surface():
    tools = IgdataapiToolkit.from_api_key("ig_live_test", include=["instagram_get_user"]).get_tools()
    assert [t.name for t in tools] == ["instagram_get_user"]


def test_exclude_drops_a_tool():
    tools = IgdataapiToolkit.from_api_key("ig_live_test", exclude=["instagram_get_post_comments"]).get_tools()
    assert "instagram_get_post_comments" not in [t.name for t in tools]


def test_the_toolkit_shares_one_client():
    tools = IgdataapiToolkit.from_api_key("ig_live_test").get_tools()
    assert len({id(t.client) for t in tools}) == 1


def test_every_tool_describes_what_it_costs():
    for tool in IgdataapiToolkit.from_api_key("ig_live_test").get_tools():
        text = tool.description.lower()
        assert "20 credits" in text or "free" in text

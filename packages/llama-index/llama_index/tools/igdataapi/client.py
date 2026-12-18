"""HTTP client for the igdataapi.com REST API.

The tools hand the model the JSON the API returns, unchanged, so it sees
``credits_charged`` and ``balance_remaining`` on every call and can stop before
the balance runs out.
"""

from __future__ import annotations

import os
from typing import Any, Mapping

import httpx

BASE_URL = "https://api.igdataapi.com"

#: Failures the model can act on: try another username, fix a shortcode, tell
#: the user the balance is empty or the account is private. These come back as data.
_REPORTED = frozenset({400, 402, 403, 404})


class IgdataapiError(RuntimeError):
    """A call failed in a way the model cannot repair."""

    def __init__(self, message: str, *, code: str = "", status: int = 0, request_id: str = "") -> None:
        super().__init__(message)
        self.code = code
        self.status = status
        self.request_id = request_id


class IgdataapiAuthError(IgdataapiError):
    """The key is missing, unknown or revoked. A configuration fault."""


def _problem(response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
    except ValueError:
        body = {}
    return body if isinstance(body, dict) else {}


class IgdataapiClient:
    """Thin wrapper over the REST API. Sync and async, one key.

    Args:
        api_key: Key from https://igdataapi.com/dashboard (it starts with
            ``ig_live_``). Read from ``IGDATAAPI_KEY`` when not given.
        base_url: Override for testing or for a private deployment.
        timeout: Seconds per request.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = BASE_URL,
        timeout: float = 30.0,
        client: httpx.Client | None = None,
        async_client: httpx.AsyncClient | None = None,
    ) -> None:
        key = api_key or os.environ.get("IGDATAAPI_KEY")
        if not key:
            raise IgdataapiAuthError(
                "No API key. Pass api_key=... or set IGDATAAPI_KEY. "
                "Get one at https://igdataapi.com/dashboard."
            )
        self.api_key = key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client = client
        self._async_client = async_client

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "x-api-key": self.api_key,
            "accept": "application/json",
            "user-agent": "llama-index-tools-igdataapi",
        }

    def _handle(self, response: httpx.Response) -> dict[str, Any]:
        if response.status_code < 400:
            return _problem(response)

        body = _problem(response)
        error = body.get("error") or {}
        code = str(error.get("code") or "")
        message = str(error.get("message") or response.reason_phrase or "request failed")
        request_id = str(body.get("request_id") or "")

        if response.status_code == 401:
            raise IgdataapiAuthError(
                f"{message} (code {code or 'invalid_key'}). "
                "Check IGDATAAPI_KEY against https://igdataapi.com/dashboard.",
                code=code,
                status=401,
                request_id=request_id,
            )
        if response.status_code in _REPORTED:
            # Nothing was charged for these. Let the model read and decide.
            return body
        raise IgdataapiError(
            f"{message} (HTTP {response.status_code}, code {code}, request {request_id})",
            code=code,
            status=response.status_code,
            request_id=request_id,
        )

    @staticmethod
    def _clean(params: Mapping[str, Any] | None) -> dict[str, Any]:
        return {k: v for k, v in (params or {}).items() if v is not None}

    def get(self, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        client = self._client
        if client is None:
            with httpx.Client(timeout=self.timeout) as fresh:
                return self._handle(
                    fresh.get(f"{self.base_url}{path}", params=self._clean(params), headers=self._headers)
                )
        return self._handle(
            client.get(f"{self.base_url}{path}", params=self._clean(params), headers=self._headers)
        )

    async def aget(self, path: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        client = self._async_client
        if client is None:
            async with httpx.AsyncClient(timeout=self.timeout) as fresh:
                return self._handle(
                    await fresh.get(
                        f"{self.base_url}{path}", params=self._clean(params), headers=self._headers
                    )
                )
        return self._handle(
            await client.get(f"{self.base_url}{path}", params=self._clean(params), headers=self._headers)
        )

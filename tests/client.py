import asyncio
from typing import TypeAlias

import httpx
from fastapi import FastAPI

JsonValue: TypeAlias = (
    None
    | bool
    | int
    | float
    | str
    | list["JsonValue"]
    | dict[str, "JsonValue"]
)


class ASGITestClient:
    __test__ = False

    def __init__(self, app: FastAPI) -> None:
        self._app = app

    async def _send(
        self,
        method: str,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
        params: dict[str, str | int | bool] | None = None,
    ) -> httpx.Response:
        transport = httpx.ASGITransport(app=self._app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.request(
                method,
                url,
                json=json,
                params=params,
            )

    def request(
        self,
        method: str,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
        params: dict[str, str | int | bool] | None = None,
    ) -> httpx.Response:
        return asyncio.run(
            self._send(method, url, json=json, params=params)
        )

    def get(
        self,
        url: str,
        *,
        params: dict[str, str | int | bool] | None = None,
    ) -> httpx.Response:
        return self.request("GET", url, params=params)

    def post(
        self,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
    ) -> httpx.Response:
        return self.request("POST", url, json=json)

    def put(
        self,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
    ) -> httpx.Response:
        return self.request("PUT", url, json=json)

    def delete(self, url: str) -> httpx.Response:
        return self.request("DELETE", url)

import asyncio
import json
from dataclasses import dataclass
from typing import Any, TypeAlias
from urllib.parse import parse_qsl, urlencode, urlsplit

from fastapi import FastAPI
from starlette.types import Message, Scope

JsonValue: TypeAlias = (
    None
    | bool
    | int
    | float
    | str
    | list["JsonValue"]
    | dict[str, "JsonValue"]
)


@dataclass
class TestResponse:
    status_code: int
    content: bytes

    def json(self) -> Any:
        return json.loads(self.content)


class ASGITestClient:
    __test__ = False

    def __init__(self, app: FastAPI) -> None:
        self._app = app

    async def _send(
        self,
        method: str,
        url: str,
        *,
        json_body: dict[str, JsonValue] | None = None,
        params: dict[str, str | int | bool] | None = None,
    ) -> TestResponse:
        parsed_url = urlsplit(url)
        query_parameters = parse_qsl(parsed_url.query, keep_blank_values=True)
        if params is not None:
            query_parameters.extend(
                (key, str(value)) for key, value in params.items()
            )

        body = (
            json.dumps(json_body).encode("utf-8")
            if json_body is not None
            else b""
        )
        headers = [(b"host", b"testserver")]
        if json_body is not None:
            headers.append((b"content-type", b"application/json"))

        scope: Scope = {
            "type": "http",
            "asgi": {"version": "3.0", "spec_version": "2.3"},
            "http_version": "1.1",
            "method": method,
            "scheme": "http",
            "path": parsed_url.path,
            "raw_path": parsed_url.path.encode("utf-8"),
            "query_string": urlencode(query_parameters).encode("ascii"),
            "root_path": "",
            "headers": headers,
            "client": ("testclient", 50000),
            "server": ("testserver", 80),
        }
        response_status = 500
        response_chunks: list[bytes] = []
        request_sent = False

        async def receive() -> Message:
            nonlocal request_sent
            if request_sent:
                return {"type": "http.disconnect"}
            request_sent = True
            return {
                "type": "http.request",
                "body": body,
                "more_body": False,
            }

        async def send(message: Message) -> None:
            nonlocal response_status
            if message["type"] == "http.response.start":
                response_status = message["status"]
            elif message["type"] == "http.response.body":
                response_chunks.append(message.get("body", b""))

        await self._app(scope, receive, send)
        return TestResponse(response_status, b"".join(response_chunks))

    def request(
        self,
        method: str,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
        params: dict[str, str | int | bool] | None = None,
    ) -> TestResponse:
        return asyncio.run(
            self._send(method, url, json_body=json, params=params)
        )

    def get(
        self,
        url: str,
        *,
        params: dict[str, str | int | bool] | None = None,
    ) -> TestResponse:
        return self.request("GET", url, params=params)

    def post(
        self,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
    ) -> TestResponse:
        return self.request("POST", url, json=json)

    def put(
        self,
        url: str,
        *,
        json: dict[str, JsonValue] | None = None,
    ) -> TestResponse:
        return self.request("PUT", url, json=json)

    def delete(self, url: str) -> TestResponse:
        return self.request("DELETE", url)

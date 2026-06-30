"""Tests du cablage des dependances (assemblage du dispatcher)."""

from __future__ import annotations

import types

import httpx

from app.api.deps import build_dispatcher, get_dispatcher, get_http_client
from app.services.dispatcher import ToolDispatcher


async def test_build_dispatcher_returns_tool_dispatcher():
    async with httpx.AsyncClient() as client:
        dispatcher = build_dispatcher(client)
    assert isinstance(dispatcher, ToolDispatcher)


async def test_get_http_client_and_get_dispatcher_from_request():
    async with httpx.AsyncClient() as client:
        request = types.SimpleNamespace(
            app=types.SimpleNamespace(state=types.SimpleNamespace(http_client=client))
        )
        assert get_http_client(request) is client
        assert isinstance(get_dispatcher(request), ToolDispatcher)

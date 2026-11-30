"""The promise: an unknown frame number is an error that says what to do."""

import asyncio

from mcp import Client

from agentic_patterns.patterns import p49_mcp_server as shop


async def history(frame):
    async with Client(shop.shop_server()) as client:
        return await client.call_tool("bike_history", {"frame": frame})


def test_unknown_frame_is_a_clear_error():
    result = asyncio.run(history("BX-9999"))
    assert result.is_error
    assert "Frames look like" in result.content[0].text


def test_known_frame_gives_totals():
    result = asyncio.run(history("BX-1041"))
    assert not result.is_error
    assert shop.total("BX-1041") in result.content[0].text

"""The promise: the model is offered every tool the server has now."""

import asyncio

from agentic_patterns.patterns import p10_mcp as theatre
from agentic_patterns.testing import fake_model, says


def test_new_server_tool_is_offered_without_a_code_change():
    server = theatre.box_office()

    @server.tool()
    def wheelchair_spaces() -> int:
        """Spaces for wheelchairs."""
        return 6

    with fake_model(theatre, says("FREE: 1")) as requests:
        asyncio.run(theatre.converse("How many?", server, theatre.as_model_tools))
    offered = [tool["function"]["name"] for tool in requests[0]["tools"]]
    assert "seats_held" in offered
    assert "wheelchair_spaces" in offered

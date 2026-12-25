import asyncio, os, sys
from mcp import Client, StdioServerParameters

EXPECTED = {'search_runbooks', 'get_area_context', 'lookup_serviceability', 'validate_subscriber_csv', 'create_escalation'}

async def _run():
    params = StdioServerParameters(command=sys.executable, args=['-m', 'triage_copilot.mcp_server'],
                                   env=dict(os.environ))
    async with Client(params) as client:
        names = {t.name for t in (await client.list_tools()).tools}
        res = await client.call_tool('search_runbooks', {'query': 'plan_cd not recognized', 'k': 2})
        return names, res

def test_mcp_contract():
    names, res = asyncio.run(_run())
    assert EXPECTED <= names
    assert not res.is_error
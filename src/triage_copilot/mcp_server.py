import logging, sys
from mcp.server import MCPServer
from triage_copilot.config import Settings
from triage_copilot.tools.core import build_tools

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
mcp = MCPServer('isp-triage')
_tools = None

def tools():
    global _tools
    if _tools is None:
        _tools = build_tools(Settings())
    return _tools

@mcp.tool()
def search_runbooks(query: str, k: int = 4) -> list[dict]:
    '''Hybrid keyword and vector search over ISP runbooks. Returns chunk_id, doc_id, title, text, score.'''
    return tools().search_runbooks(query, k)

@mcp.tool()
def get_area_context(tract_geoid: str) -> dict | None:
    '''Census tract context: households, share with no internet subscription, served/underserved/unserved counts.'''
    return tools().get_area_context(tract_geoid)

@mcp.tool()
def lookup_serviceability(tract_geoid: str) -> dict:
    '''FCC National Broadband Map data aggregated to a tract: tier counts and top providers by technology and max speeds.'''
    return tools().lookup_serviceability(tract_geoid)

@mcp.tool()
def validate_subscriber_csv(csv_text: str) -> dict:
    '''Validate a legacy subscriber export. Returns failing rules with counts and row numbers, never customer values.'''
    return tools().validate_subscriber_csv(csv_text)

@mcp.tool()
def create_escalation(packet: dict) -> dict:
    '''Write an escalation packet to the outbox. Idempotent by ticket_id.'''
    return tools().create_escalation(packet)

if __name__ == '__main__':
    mcp.run()
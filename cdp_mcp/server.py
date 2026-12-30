"""CDP-MCP Free server — FastMCP, stdio/SSE. Launch Chrome first:
  chrome --remote-debugging-port=9222 --user-data-dir=C:\\Users\\USER\\chrome-cdp-profile
"""
from fastmcp import FastMCP
from .tools import browser as b

mcp = FastMCP("CDP-MCP Free")

mcp.tool()(b.navigate)
mcp.tool()(b.eval_js)
mcp.tool()(b.click)
mcp.tool()(b.fill)
mcp.tool()(b.snapshot)
mcp.tool()(b.tabs)
mcp.tool()(b.get_cookies)
mcp.tool()(b.wait_for)
mcp.tool()(b.scrape_dom)
mcp.tool()(b.screenshot)

def main():
    mcp.run()

if __name__ == "__main__":
    main()

import mcp
from mcp.client.streamable_http import streamablehttp_client
import json
import base64
import asyncio

config = {
    "browserZone": "mcp_browser",
    "webUnlockerZone": "mcp_unlocker"
}
config_b64 = base64.b64encode(json.dumps(config).encode()).decode()
smithery_api_key = "3da35c33-615c-45ca-8c5c-eb4e937afd72"

url = f"https://server.smithery.ai/@luminati-io/brightdata-mcp/mcp?config={config_b64}&api_key={smithery_api_key}&profile=formal-toad-UUvJZ0"

async def scrape_one(session, target_url):
    try:
        print(f"Scraping: {target_url}")
        nav_result = await session.call_tool("scraping_browser_navigate", {"url": target_url})
        print("Navigate result:", nav_result)

        # Wait for page body to load
        await session.call_tool("scraping_browser_wait_for", {"selector": "body", "timeout": 5000})

        text_result = await session.call_tool("scraping_browser_get_text", {})
        actual_text = text_result.content[0].text if text_result.content else ""
        return actual_text
    except Exception as e:
        print(f"❌ Error scraping {target_url}: {e}")
        return f"Failed to scrape: {target_url}"

async def scrape_urls(url_list):
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with mcp.ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            print(f"Available tools: {', '.join([t.name for t in tools_result.tools])}")

            # Run all scrapes concurrently
            tasks = [scrape_one(session, target_url) for target_url in url_list]
            scraped_texts = await asyncio.gather(*tasks)

            return scraped_texts

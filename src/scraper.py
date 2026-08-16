import asyncio
import aiohttp
from bs4 import BeautifulSoup


async def scrape_page(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            html = await response.text()

            soup = BeautifulSoup(html, "html.parser")

            title = soup.title.text if soup.title else "No title"

            print("Status:", response.status)
            print("Title:", title)


asyncio.run(scrape_page("https://example.com"))
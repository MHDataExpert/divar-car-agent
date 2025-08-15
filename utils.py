from typing import Optional
import httpx
import asyncio
import re



def run_async(coro):
    """Helper function to run async code in a sync context like Streamlit."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


async def fetch_divar_page(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers, timeout=15.0)
        response.raise_for_status()
        return response.text

def build_divar_url(query: str, min_price: Optional[int], max_price: Optional[int], city: str) -> str:
    """Build Divar URL with query and price filters."""
    base_url = f'https://divar.ir/s/{city}/auto'
    params = []
    
    if query:
        params.append(f"q={query}")
    if min_price is not None:
        params.append(f"price-min={min_price}")
    if max_price is not None:
        params.append(f"price-max={max_price}")
    
    if params:
        base_url += '?' + '&'.join(params)
    
    return base_url

def to_int(value: Optional[str]) -> Optional[int]:
    if not value:
        return None
    digits = re.sub(r"[^\d]", "", value)
    return int(digits) if digits else None

def get_value(dictionary: dict, key: str) -> Optional[str]:
    return dictionary.get(key)
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain.tools import StructuredTool
from langchain_core.messages import SystemMessage, HumanMessage
from config import system_prompt,BASE_URL, MODEL_NAME,API_KEY
from scraping import extract_search_results, extract_product_data
from utils import fetch_divar_page, build_divar_url
from pydantic_models import DivarSearchToolInput
import logging
from typing import List, Dict, Optional
import asyncio
from utils import run_async



def format_results(results: List[Dict]) -> str:
    if not results:
        return "⚠️ هیچ خودرویی با شرایط مورد نظر پیدا نشد."
    
    formatted = []
    for i, item in enumerate(results, start=1):
        formatted.append(
            f"""🔹 **خودرو {i}**
🚗 مدل: {item['title']}
💰 قیمت: {item['price']}
📏 کارکرد: {item['kilometers']}
📍 مکان: {item['city']}
🔗 [لینک آگهی]({item['link']})
"""
        )
    return "\n".join(formatted)

def search_products(query: str, city: str = "shiraz", min_price: Optional[int] = None, max_price: Optional[int] = None, max_results: int = 10) -> List[Dict]:
    """
    Used for searching car listings on the Divar website in Iran.
    Takes the car name (query) and optionally the minimum (min_price) and maximum price (max_price) in Toman.
    This tool is useful for finding the price, mileage, and listing links of cars.
    """
    search_input = DivarSearchToolInput(query=query, min_price=min_price, max_price=max_price, city=city)
    url = build_divar_url(search_input.query, search_input.min_price, search_input.max_price, search_input.city)
    html = run_async(fetch_divar_page(url))
    products = extract_search_results(html, max_results)
    return format_results(products)

def scrape_product(product_url: str) -> str:
    "This function is used to retrieve more info about a product by the link that we get from search_products function"
    html = run_async(fetch_divar_page(product_url))
    product_data = extract_product_data(html, product_url)
    return product_data

def create_car_agent():
    model = ChatOpenAI(
        model=MODEL_NAME,
        api_key=API_KEY,
        base_url=BASE_URL
    )
    tools = [
        StructuredTool.from_function(
            func=search_products,
            name="DivarCarSearch",
            description="برای جستجوی آگهی خودرو در سایت دیوار ایران استفاده می‌شود."
        ),
        StructuredTool.from_function(
            func=scrape_product,
            name="DivarCarSearchDetail",
            description="از این تابع وقتی استفاده میشود که ما بخواهیم اطلاعات بیشتری در مورد یکی از محصول های استخراج شده توسط تابع search product استخراج کنیم اطلاعات اضافی شامل رنگ خودرو وضعیت بدنه موتور گیربوکس توضیحلت فروشنده هست "
        )
    ]
    checkpointer = MemorySaver()
    agent = create_react_agent(model, tools, checkpointer=checkpointer)
    return agent, checkpointer


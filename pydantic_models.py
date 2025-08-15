from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re
from langchain_openai import ChatOpenAI

import os
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()

# بررسی API key
API_KEY = os.getenv("OPENROUTER_API_KEY")






class DivarSearchToolInput(BaseModel):
    query: str = Field(..., description="Keyword or product name to search.")
    min_price: Optional[int] = Field(None, description="Minimum price in Iranian Toman.")
    max_price: Optional[int] = Field(None, description="Maximum price in Iranian Toman.")
    city: str = Field(..., description="City to search in")
    @field_validator("city")
    @classmethod
    def convert_city_to_english(cls, value: str) -> str:
        value = value.strip()
        # شناسایی اینکه ورودی فارسی هست یا نه
        persian_pattern = re.compile(r'[\u0600-\u06FF]')
        is_persian = bool(persian_pattern.search(value))

        if is_persian:
            try:
                # فراخوانی مدل LLM برای تبدیل نام فارسی به انگلیسی
                from langchain_openai import ChatOpenAI
                model = ChatOpenAI(
                    model="google/gemini-2.0-flash-001",
                    api_key=API_KEY,
                    base_url="https://openrouter.ai/api/v1"
                )
                prompt = f"Convert the following Persian city name to English you have to return only the given word: {value}"
                english_city = model.predict(prompt)
                return english_city.strip().lower()
            except Exception as e:
                print(f"❌ خطا در تبدیل نام شهر: {e}")
                return "tehran"  # پیش‌فرض
        else:
            return value.lower()
from typing import List, Dict
from bs4 import BeautifulSoup
import logging
from utils import fetch_divar_page, to_int, get_value

# تنظیم لاگ برای دیباگ
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_search_results(html_content: str, max_results: int = 10) -> List[Dict]:
    """
    Extract product listings from Divar HTML content.
    
    Args:
        html_content (str): HTML content of the Divar search page.
        max_results (int): Maximum number of results to extract (default: 10).
    
    Returns:
        List[Dict]: List of dictionaries containing product details.
    """
    try:
        # ایجاد شیء BeautifulSoup برای پارس کردن HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        products = []

        # انتخابگر CSS برای یافتن کانتینرهای آگهی‌ها
        listing_containers = soup.select("article[class*='post-card']")

        if not listing_containers:
            logger.warning("No listing containers found. Check CSS selector or HTML structure.")
            logger.debug(f"HTML sample: {html_content[:500]}")
            return products

        # محدود کردن به تعداد حداکثر نتایج
        for container in listing_containers[:max_results]:
            try:
                # استخراج عنوان آگهی
                title_tag = container.select_one("h2[class*='post-card__title']")
                title = title_tag.text.strip() if title_tag else "ندارد"

                # استخراج لینک آگهی
                link_tag = container.select_one("a[class*='post-card__action']")
                link = "https://divar.ir" + link_tag["href"] if link_tag and link_tag.get("href") else "ندارد"

                # استخراج توضیحات (قیمت و کیلومتر)
                description_divs = container.select("div[class*='post-card__description']")
                price = description_divs[1].text.strip() if len(description_divs) > 1 else "نامشخص"
                kilometers = description_divs[0].text.strip() if description_divs else "نامشخص"

                # استخراج شهر (تلاش با چند انتخابگر ممکن)
                city_tag = container.select_one("span[class*='post-card__bottom-description']") or \
                          container.select_one("span[class*='location']") or \
                          container.select_one("div[class*='post-card__subtitle']")
                city = city_tag.text.strip() if city_tag else "نامشخص"

                # افزودن اطلاعات به لیست محصولات
                products.append({
                    "title": title,
                    "price": price,
                    "kilometers": kilometers,
                    "city": city,
                    "link": link
                })

            except Exception as e:
                logger.error(f"Error processing listing: {e}")
                continue

        logger.info(f"Extracted {len(products)} products")
        return products

    except Exception as e:
        logger.error(f"Error parsing HTML: {e}")
        return []

def extract_product_data(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, 'html.parser')
    car_details = {}

    name_element = soup.select_one("h1.kt-page-title__title.kt-page-title__title--responsive-sized")
    car_details["name"] = name_element.text.strip() if name_element else None

    image_element = soup.select_one("div.kt-base-carousel__slides img")
    if image_element:
        img_src = image_element.get("src", "")
        if img_src.startswith("//"):
            img_src = "https:" + img_src
        elif img_src.startswith("/"):
            img_src = "https://divar.ir" + img_src
        car_details["image"] = img_src

    year_element = soup.select_one("tr.kt-group-row__data-row > td:nth-child(2)")
    car_details["year"] = year_element.text.strip() if year_element else None

    mileage_element = soup.select_one("tr.kt-group-row__data-row > td:nth-child(1)")
    car_details["mileage"] = mileage_element.text.strip() if mileage_element else None

    color_element = soup.select_one("tr.kt-group-row__data-row > td:nth-child(3)")
    car_details["color"] = color_element.text.strip() if color_element else None

    detail_rows = soup.select("div.kt-base-row.kt-unexpandable-row")
    for row in detail_rows:
        label = row.select_one("p.kt-base-row__title")
        value = row.select_one("div.kt-base-row__end.kt-unexpandable-row__value-box > p")
        if label and value:
            car_details[label.text.strip()] = value.text.strip()

    seller_elements = soup.select("div.kt-base-row__end > div")
    if len(seller_elements) >= 3:
        car_details["engine"] = seller_elements[0].text.strip()
        car_details["chassis"] = seller_elements[1].text.strip()
        car_details["body"] = seller_elements[2].text.strip()

    description_elements = soup.select("p.kt-description-row__text.kt-description-row__text--primary")
    if description_elements:
        car_details["description"] = description_elements[-1].text.strip()

    return {
        "name": get_value(car_details, 'name'),
        "image_url": get_value(car_details, 'image'),
        "mileage": to_int(get_value(car_details, 'mileage')),
        "year": to_int(get_value(car_details,'year')),
        "color": get_value(car_details, 'color'),
        "Third_Party_Insurance": get_value(car_details, 'مهلت بیمهٔ شخص ثالث'),
        "Transmission": get_value(car_details, 'گیربکس'),
        "Fuel_Type": get_value(car_details, 'نوع سوخت'),
        "Base_Price": to_int(get_value(car_details, 'قیمت پایه')),
        "engine": get_value(car_details, 'engine'),
        "chassis": get_value(car_details, 'chassis'),
        "body": get_value(car_details, 'body'),
        "description": get_value(car_details, 'description')
    }

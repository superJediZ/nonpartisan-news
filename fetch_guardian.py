import os

import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GUARDIAN_API_KEY")

url = "https://content.guardianapis.com/search"
params = {
    "q": "artificial intelligence",
    "show-fields": "headline,trailText,thumbnail",
    "page-size": 5,
    "api-key": API_KEY,
}

response = httpx.get(url, params=params)
print("Status code:", response.status_code)

data = response.json()
for item in data["response"]["results"]:
    fields = item.get("fields", {})
    print(item["webPublicationDate"])
    print(fields.get("headline", item["webTitle"]))
    print(item["webUrl"])
    print("---")
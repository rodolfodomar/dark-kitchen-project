# src/02-extract-stores.py
import json

import requests

# --- File Paths ---
# The script is in 'src/', so we use '../' to go up one level.
CONFIG_FILE = "../config/ifood-api-credentials.json"
OUTPUT_FILE = "../data/raw/raw-stores-ifood.json"

# --- API Configuration ---
URL = "https://desktop-marketplace.ifood.com.br/v2/bm/home?latitude=-8.047445&longitude=-34.892479&channel=IFOOD&size=300&alias=HOME_FOOD_DELIVERY"

PAYLOAD = {
    "supported-headers": ["OPERATION_HEADER"],
    "supported-cards": [
        "MERCHANT_LIST", "CATALOG_ITEM_LIST", "CATALOG_ITEM_LIST_V2", "CATALOG_ITEM_LIST_V3",
        "FEATURED_MERCHANT_LIST", "CATALOG_ITEM_CAROUSEL", "CATALOG_ITEM_CAROUSEL_V2",
        "CATALOG_ITEM_CAROUSEL_V3", "BIG_BANNER_CAROUSEL", "IMAGE_BANNER",
        "MERCHANT_LIST_WITH_ITEMS_CAROUSEL", "SMALL_BANNER_CAROUSEL", "NEXT_CONTENT",
        "MERCHANT_CAROUSEL", "MERCHANT_TILE_CAROUSEL", "SIMPLE_MERCHANT_CAROUSEL",
        "INFO_CARD", "MERCHANT_LIST_V2", "ROUND_IMAGE_CAROUSEL", "BANNER_GRID",
        "MEDIUM_IMAGE_BANNER", "MEDIUM_BANNER_CAROUSEL", "RELATED_SEARCH_CAROUSEL", "ADS_BANNER"
    ],
    "supported-actions": [
        "catalog-item", "item-details", "merchant", "page", "card-content",
        "last-restaurants", "webmiddleware", "reorder", "search", "groceries", "home-tab"
    ],
    "feed-feature-name": "",
    "faster-overrides": ""
}

def main():
    """
    Main function to fetch store data from the iFood API and save it to a JSON file.
    """
    # Read the configuration file
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ ERROR: Configuration file '{CONFIG_FILE}' not found.")
        print("Please create the file with your iFood credentials.")
        return
    except json.JSONDecodeError:
        print(f"❌ ERROR: Configuration file '{CONFIG_FILE}' is not a valid JSON.")
        return

    # HTTP Headers
    headers = {
        "Authorization": config.get("AUTH_TOKEN"),
        "Content-Type": "application/json",
        "Accept": "application/json, text/plain, */*",
        "x-ifood-user-id": config.get("ACCOUNT_ID"),
        "x-ifood-device-id": config.get("X_IFOOD_DEVICE_ID"),
        "x-ifood-session-id": config.get("X_IFOOD_SESSION_ID"),
        "x-client-application-key": "41a266ee-51b7-4c37-9e9d-5cd331f280d5",
        "platform": "Desktop",
        "origin": "https://www.ifood.com.br",
        "referer": "https://www.ifood.com.br/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0",
        "app_version": "9.123.0"
    }

    try:
        # Make the request
        response = requests.post(URL, headers=headers, json=PAYLOAD)

        # Check the status
        if response.status_code == 200:
            data = response.json()

            # Save to a file
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            merchant_count = 0
            # Adjustment: Added 'ROUND_IMAGE_CAROUSEL' to count all restaurant sections
            card_types_to_count = [
                "MERCHANT_LIST", "MERCHANT_LIST_V2", "SIMPLE_MERCHANT_CAROUSEL", 
                "MERCHANT_TILE_CAROUSEL", "FEATURED_MERCHANT_LIST", "ROUND_IMAGE_CAROUSEL"
            ]
            
            for section in data.get("sections", []):
                for card in section.get("cards", []):
                    if card.get("cardType") in card_types_to_count:
                        if "contents" in card.get("data", {}):
                            merchant_count += len(card["data"]["contents"])

            print(f"🔢 Total restaurants returned: {merchant_count}")
            print(f"✅ JSON saved successfully to '{OUTPUT_FILE}'")
        else:
            print(f"❌ Request error: {response.status_code}")
            print(response.text)

    except requests.exceptions.RequestException as e:
        print(f"❌ Connection failed: {e}")
    except Exception as e:
        print(f"❌ An exception occurred: {e}")

if __name__ == "__main__":
    main()
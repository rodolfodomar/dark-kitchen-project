# src/04-extract-menus.py
import json
import time

import requests
from tqdm import tqdm

# --- Constants ---
CONFIG_FILE = "../config/ifood-api-credentials.json"
IDS_FILE = "../data/processed/processed-store-ids.json"
OUTPUT_FILE = "../data/raw/raw-menus-ifood.ndjson"
BASE_URL = "https://desktop-marketplace.ifood.com.br/v1/bm/merchants/{}/catalog?latitude=-8.047445&longitude=-34.892479"

def parse_menu_data(response_json, restaurant_id):
    """
    Extracts relevant information from the menu JSON.
    """
    menu_items = []
    data = response_json.get("data", {})
    restaurant_name = data.get("name", "Name not found")

    # Navigate the correct structure: data -> menu -> (list of categories) -> items
    menu_categories = data.get("menu", [])
    for category in menu_categories:
        category_name = category.get("name", "Uncategorized")
        for item in category.get("itens", []):
            menu_items.append({
                "category": category_name,
                "name": item.get("description"),
                "description": item.get("details"),
                "price": item.get("unitPrice", 0.0),
                "original_price": item.get("unitOriginalPrice"),
                "id": item.get("id")
            })

    return {
        "restaurantId": restaurant_id,
        "restaurantName": restaurant_name,
        "menu": menu_items
    }

def main():
    """Main function to orchestrate the menu extraction."""
    print("🚀 Starting iFood menu extraction...")

    # 1. Load configuration and ID files
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
        with open(IDS_FILE, "r", encoding="utf-8") as f:
            restaurant_ids = json.load(f)
    except FileNotFoundError as e:
        print(f"❌ ERROR: File not found - {e.filename}. Make sure '{CONFIG_FILE}' and '{IDS_FILE}' exist.")
        return
    
    # 2. Prepare request headers
    headers = {
        "Authorization": config["AUTH_TOKEN"],
        "accept": "application/json, text/plain, */*",
        "app_version": "9.123.0",
        "origin": "https://www.ifood.com.br",
        "platform": "Desktop",
        "referer": "https://www.ifood.com.br/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0",
        "x-client-application-key": "41a266ee-51b7-4c37-9e9d-5cd331f280d5",
        "x-ifood-device-id": config["X_IFOOD_DEVICE_ID"],
        "x-ifood-session-id": config["X_IFOOD_SESSION_ID"],
        "x-ifood-user-id": config["ACCOUNT_ID"],
    }
    
    all_menus_data = []
    
    # 3. Iterate through IDs and make requests
    print(f"✔️ Found {len(restaurant_ids)} restaurant IDs. Fetching menus...")
    for restaurant_id in tqdm(restaurant_ids, desc="Progress"):
        url = BASE_URL.format(restaurant_id)
        
        try:
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                menu_json = response.json()
                parsed_data = parse_menu_data(menu_json, restaurant_id)
                all_menus_data.append(parsed_data)
            else:
                print(f"⚠️ WARNING: Failed to fetch menu for ID {restaurant_id}. Status: {response.status_code}")

            time.sleep(0.5) # Pause to avoid overwhelming the API

        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error for ID {restaurant_id}: {e}")
            continue

    # 4. Save the final result
    if all_menus_data:
        print(f"\nSaving {len(all_menus_data)} records to '{OUTPUT_FILE}' in NDJSON format...")
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            for entry in all_menus_data:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
                
        print("\n" + "="*40)
        print(f"🎉 SUCCESS! Data was saved to '{OUTPUT_FILE}'.")
        print("="*40)
    else:
        print("\n⚠️ No menus were extracted.")

if __name__ == "__main__":
    main()
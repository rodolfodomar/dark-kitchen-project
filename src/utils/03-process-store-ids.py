# src/03-process-store-ids.py
import json


def process_store_data(
    input_filepath="../data/raw/raw-stores-ifood.json",
    output_cleaned_path="../data/processed/cleaned-stores-bigquery.ndjson",
    output_ids_path="../data/processed/processed-store-ids.json"
):
    """
    Reads the raw API JSON file, extracts the list of restaurants,
    and saves two files:
    1. A cleaned NDJSON file with full store data, ready for BigQuery.
    2. A simple JSON list of store IDs for the next pipeline step.
    """
    print(f"🔄 Processing store data from '{input_filepath}'...")
    try:
        with open(input_filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ ERROR: File '{input_filepath}' not found.")
        return False
    except json.JSONDecodeError:
        print(f"❌ ERROR: File '{input_filepath}' does not contain valid JSON.")
        return False

    stores_found = []
    
    # Navigate through the JSON structure to find the restaurant list
    # sections -> cards -> cardType: "MERCHANT_LIST_V2" -> data -> contents
    for section in data.get("sections", []):
        if section.get("type") == "RANKING":
            for card in section.get("cards", []):
                if card.get("cardType") == "MERCHANT_LIST_V2":
                    merchants = card.get("data", {}).get("contents", [])
                    if merchants:
                        print(f"🔎 Found a list with {len(merchants)} restaurants.")
                        stores_found.extend(merchants)

    if not stores_found:
        print("⚠️ No restaurants found in the expected JSON structure.")
        return False

    # --- Save the cleaned full store data as NDJSON ---
    with open(output_cleaned_path, 'w', encoding='utf-8') as f:
        for store in stores_found:
            f.write(json.dumps(store, ensure_ascii=False) + '\n')
            
    print(f"✔️ Data from {len(stores_found)} stores saved to '{output_cleaned_path}' (NDJSON format).")

    # --- Extract only the IDs and save to a separate JSON file ---
    store_ids = [store.get("id") for store in stores_found if store.get("id")]
    with open(output_ids_path, 'w', encoding='utf-8') as f:
        json.dump(store_ids, f, ensure_ascii=False, indent=2)

    print(f"✔️ {len(store_ids)} store IDs extracted and saved to '{output_ids_path}'.")
    return True

if __name__ == "__main__":
    process_store_data()
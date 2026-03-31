import os
import glob
import time
import shutil
import json
import pandas as pd
from dotenv import load_dotenv
from sp_api.api import ListingsItems
from sp_api.base import Marketplaces

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION FROM ENVIRONMENT ---
credentials = {
    "lwa_app_id": os.getenv("LWA_APP_ID"),
    "lwa_client_secret": os.getenv("LWA_CLIENT_SECRET"),
    "refresh_token": os.getenv("REFRESH_TOKEN"),
    "aws_access_key": os.getenv("AWS_ACCESS_KEY"),
    "aws_secret_key": os.getenv("AWS_SECRET_KEY"),
    "role_arn": os.getenv("ROLE_ARN"),
}

MARKETPLACE = Marketplaces.US
SELLER_ID = os.getenv("SELLER_ID")
LISTINGS_DIR = os.getenv("LISTINGS_DIR")
LANGUAGE_TAG = "en_US"
IMAGE_KEY_NAME = "media_location"

# Initialize API
listings_api = ListingsItems(credentials=credentials, marketplace=MARKETPLACE)

def clean_text(text):
    if not text: return ""
    return str(text).replace("**", "").replace("  ", " ").strip()

def is_valid_url(val):
    return str(val).lower().strip().startswith("http")

def get_actual_product_type(sku):
    try:
        time.sleep(0.2)
        response = listings_api.get_listings_item(
            sellerId=SELLER_ID,
            sku=sku,
            marketplaceIds=[MARKETPLACE.marketplace_id],
            includedData=['summaries']
        )
        if response.payload and 'summaries' in response.payload:
            return response.payload['summaries'][0].get('productType')
    except Exception:
        pass
    return "PRODUCT"

def build_patches(row, include_secondary_images=True):
    patches = []
    
    # 1. Text Fields
    title = clean_text(row.get('Title', ''))
    if title: patches.append({"op": "replace", "path": "/attributes/item_name", "value": [{"value": title, "language_tag": LANGUAGE_TAG}]})

    desc = clean_text(row.get('Description', ''))
    if desc: patches.append({"op": "replace", "path": "/attributes/product_description", "value": [{"value": desc, "language_tag": LANGUAGE_TAG}]})

    bullets = []
    for i in range(1, 8):
        col = f'Bullet_{i}' if f'Bullet_{i}' in row else f'Bullet Point {i}'
        txt = clean_text(row.get(col, ""))
        if txt: bullets.append({"value": txt, "language_tag": LANGUAGE_TAG})
    if bullets: patches.append({"op": "replace", "path": "/attributes/bullet_point", "value": bullets})

    # 2. Main Image
    main = row.get('Main_Image', '').strip()
    if main and is_valid_url(main):
        clean_url = main + f"?v={int(time.time())}"
        patches.append({
            "op": "replace", 
            "path": "/attributes/main_product_image_locator", 
            "value": [{IMAGE_KEY_NAME: clean_url}]
        })

    # 3. Secondary Images
    if include_secondary_images:
        for i in range(1, 9): 
            url = row.get(f'Image_{i}', "")
            if url and is_valid_url(url): 
                clean_url = str(url).strip() + f"?v={int(time.time())}"
                patches.append({
                    "op": "replace", 
                    "path": f"/attributes/other_product_image_locator_{i}", 
                    "value": [{IMAGE_KEY_NAME: clean_url}]
                })
            
    # 4. Search Terms
    st = clean_text(row.get('Search_Terms', ''))
    if st and not is_valid_url(st):
        patches.append({"op": "replace", "path": "/attributes/generic_keyword", "value": [{"value": st}]})

    # 5. Price
    rp = row.get('Price')
    if rp:
        try:
            cp = float(str(rp).replace('$', '').replace(',', '').strip())
            patches.append({"op": "replace", "path": "/attributes/purchasable_offer", "value": [{"currency": "USD", "our_price": [{"schedule": [{"value_with_tax": cp}]}]}]})
        except: pass
        
    return patches

def sync_single_file(file_path):
    print(f"\n[FILE] Processing: {os.path.basename(file_path)}")
    try:
        df = pd.read_excel(file_path)
        df = df.fillna("")
    except Exception as e:
        print(f"[ERROR] Read Error: {e}")
        return

    success_count = 0
    fail_count = 0

    for index, row in df.iterrows():
        sku = str(row.get('SKU', '')).strip()
        if not sku: continue

        product_type = get_actual_product_type(sku)
        patches = build_patches(row, include_secondary_images=True)
        if not patches: continue

        body = {"productType": product_type, "patches": patches}

        try:
            time.sleep(0.3)
            response = listings_api.patch_listings_item(
                sellerId=SELLER_ID,
                sku=sku,
                marketplaceIds=[MARKETPLACE.marketplace_id],
                body=body
            )
            
            issues = response.payload.get('issues', [])
            if issues:
                schema_error = any("other_product_image_locator" in str(i) for i in issues)
                if schema_error:
                    print(f"   [WARN] Schema Error. Retrying MAIN ONLY...")
                    patches_retry = build_patches(row, include_secondary_images=False)
                    body_retry = {"productType": product_type, "patches": patches_retry}
                    try:
                        time.sleep(0.3)
                        listings_api.patch_listings_item(
                            sellerId=SELLER_ID, sku=sku,
                            marketplaceIds=[MARKETPLACE.marketplace_id], body=body_retry
                        )
                        print(f"   [OK] Partial Success (Main Image Only): {sku}")
                        success_count += 1
                    except Exception as e:
                        print(f"   [FAIL] Retry Failed: {e}")
                        fail_count += 1
                else:
                    print(f"   [WARN] Issues found for {sku}:")
                    for i in issues: print(f"      [Issue]: {i.get('message')}")
                    fail_count += 1
            else:
                print(f"   [OK] Fully Accepted: {sku}")
                success_count += 1

        except Exception as e:
            print(f"   [ERROR] Error {sku}: {e}")
            fail_count += 1

    print(f"[DONE] Finished {os.path.basename(file_path)}: {success_count} Success, {fail_count} Failed.")

def main():
    if not LISTINGS_DIR or not os.path.exists(LISTINGS_DIR):
        print(f"[ERROR] Directory not found or not set in .env: {LISTINGS_DIR}")
        return

    files = glob.glob(os.path.join(LISTINGS_DIR, "*.xlsx"))
    if not files:
        print("[INFO] No Excel files found to sync.")
        return

    for file in files:
        sync_single_file(file)

if __name__ == "__main__":
    main()
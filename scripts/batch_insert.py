import csv
import requests
import base64
import sys
import os
import concurrent.futures

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.mysql import get_connection
from app.db.mongo import store_image

def fetch_image(url):
    try:
        res = requests.get(url, timeout=2)
        if res.status_code == 200:
            return base64.b64encode(res.content).decode()
    except Exception:
        pass
    return None

def process_user(row):
    uid = row["uid"]
    name = row["name"]
    website = row["website_url"]

    # Insert to MySQL
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT uid FROM users WHERE uid=%s", (uid,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users (uid, name) VALUES (%s, %s)", (uid, name))
        conn.commit()
    except Exception as e:
        print(f"DB Error for {uid}: {e}")
    finally:
        conn.close()

    def try_paths(base_domain):
        for path in ["/images/pfp.jpg", "/Images/pfp.jpg"]:
            url = "https://" + base_domain + path
            img = fetch_image(url)
            if img:
                return img
        return None

    # Try original URL first
    image = try_paths(website)

    # Try fallback domain if both paths fail
    if not image:
        if "web.iiit.ac.in" in website and "researchweb" not in website:
            fallback = website.replace("web.iiit.ac.in", "researchweb.iiit.ac.in")
            image = try_paths(fallback)
        elif "researchweb.iiit.ac.in" in website:
            fallback = website.replace("researchweb.iiit.ac.in", "web.iiit.ac.in")
            image = try_paths(fallback)

    if image:
        store_image(uid, image)
        return uid, True
    return uid, False

def main():
    with open("batch_data.csv", "r") as file:
        reader = list(csv.DictReader(file))
        
    print(f"Processing {len(reader)} users concurrently...")
    with_img = 0
    count = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        futures = {executor.submit(process_user, row): row for row in reader}
        for future in concurrent.futures.as_completed(futures):
            uid, has_img = future.result()
            count += 1
            if has_img:
                with_img += 1
                sys.stdout.write(f"[{count}] stored with image: {uid}\n")
            else:
                sys.stdout.write(f"[{count}] user only (no image): {uid}\n")
                
    print(f"\ndone. {count} users processed, {with_img} with images")

if __name__ == "__main__":
    main()

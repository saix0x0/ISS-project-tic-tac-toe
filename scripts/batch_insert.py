import csv
import requests
import base64
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.mysql import get_connection
from app.db.mongo import store_image


def fetch_image(url):
    try:
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            return base64.b64encode(res.content).decode()
        return None
    except Exception:
        return None


def insert_user(uid, name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT uid FROM users WHERE uid=%s", (uid,))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (uid, name) VALUES (%s, %s)", (uid, name))
    conn.commit()
    conn.close()


def main():
    with open("batch_data.csv", "r") as file:
        reader = csv.DictReader(file)
        count = 0
        with_img = 0
        for row in reader:
            uid = row["uid"]
            name = row["name"]
            website = row["website_url"]
            image_url = "https://" + website + "/images/pfp.jpg"

            insert_user(uid, name)
            image = fetch_image(image_url)
            if image:
                store_image(uid, image)
                with_img += 1
                print(f"[{count+1}] stored with image: {uid}")
            else:
                print(f"[{count+1}] user only (no image): {uid}")
            count += 1

    print(f"\ndone. {count} users inserted, {with_img} with images")


if __name__ == "__main__":
    main()

import csv
import requests
import base64
import sys
import os

# allow importing from app/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.mysql import get_connection
from app.db.mongo import store_image


def fetch_image(url):
    try:
        res = requests.get(url, timeout=5)

        if res.status_code == 200:
            print("image found")
            return base64.b64encode(res.content).decode()

        else:
            print("image not found")
            return None

    except:
        print("error fetching image")
        return None


def insert_user(uid, name):
    conn = get_connection()
    cursor = conn.cursor()

    # check if user already exists
    cursor.execute("SELECT uid FROM users WHERE uid=%s", (uid,))
    user = cursor.fetchone()

    if not user:
        cursor.execute(
            "INSERT INTO users (uid, name) VALUES (%s, %s)",
            (uid, name)
        )

    conn.commit()
    conn.close()


def main():
    file = open("batch_data.csv", "r")
    reader = csv.DictReader(file)

    for row in reader:
        uid = row["uid"]
        name = row["name"]
        website = row["website_url"]

        image_url = "https://" + website + "/images/pfp.jpg"

        print("processing:", uid, "->", image_url)

        image = fetch_image(image_url)

        if image:
            insert_user(uid, name)
            store_image(uid, image)
            print("stored:", uid)
        else:
            print("skipped:", uid)

    file.close()
    print("done")


if __name__ == "__main__":
    main()
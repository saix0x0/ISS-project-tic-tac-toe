from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["arena"]
collection = db["images"]

def store_image(uid, image_data):
    collection.update_one(
        {"uid": uid},
        {"$set": {"image": image_data}},
        upsert=True
    )

def get_all_images():
    data = {}
    for doc in collection.find():
        data[doc["uid"]] = doc["image"]
    return data
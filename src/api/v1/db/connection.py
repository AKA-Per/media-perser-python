from mongodesu.mongolib import MongoAPI
print("CONNECTING TO THE DATABASE")
MongoAPI.connect(uri="mongodb://localhost:27017", database="media_pusher")



import os
from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv()
MONGODB_URI=os.getenv("MONGODB_URI")
DB_NAME=os.getenv("DB_NAME")


client=MongoClient(MONGODB_URI)
db=client[DB_NAME]
users_collection=db["users"]
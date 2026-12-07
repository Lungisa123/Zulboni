import os
from cs50 import SQL
from dotenv import load_dotenv

load_dotenv()

db = SQL(os.getenv("DATABASE_URL"))
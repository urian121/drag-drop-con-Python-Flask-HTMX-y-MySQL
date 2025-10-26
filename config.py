import os

class Config:
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DB = os.getenv("MYSQL_DB", "ordenador_ai")
    MYSQL_CURSORCLASS = "DictCursor"
    SECRET_KEY = os.getenv("SECRET_KEY", "urian_dev_key")

import os

class Config:
    # Configuración de MySQL para mysqlclient
    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "4825")
    MYSQL_DB = os.getenv("MYSQL_DB", "bd_drag_drop_ordenador_ai")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    
    # Configuración de Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "asdsadsad3465gg")

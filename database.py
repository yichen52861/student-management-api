import pymysql

# 数据库连接配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'school',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor  # 返回字典，不是元组
}


def get_conn():
    """每次调用返回一个新的数据库连接"""
    return pymysql.connect(**DB_CONFIG)

import sqlite3
from models import RAW

class SqliteStore:
    def __init__(self, path):
        self.cn = sqlite3.connect(path)
        cur = self.cn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS raw_values(
                ts INTEGER, src_id INTEGER, obj_id INTEGER,
                vtype INTEGER, value TEXT
            );
            CREATE TABLE IF NOT EXISTS trends(
                ts INTEGER, src_id INTEGER, obj_id INTEGER,
                vtype INTEGER, value TEXT
            );
        """)
        self.cn.commit()

    def insert_many(self, values):
        raws, trends = [], []
        for v in values:
            row = (v.ts, v.src_id, v.obj_id, v.vtype, v.value)
            if v.kind == RAW:
                raws.append(row)
            else:
                trends.append(row)
        cur = self.cn.cursor()
        if raws:
            cur.executemany("INSERT INTO raw_values VALUES (?,?,?,?,?)", raws)
        if trends:
            cur.executemany("INSERT INTO trends VALUES (?,?,?,?,?)", trends)
        self.cn.commit()

    def close(self):
        self.cn.close()
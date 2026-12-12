import json
import os
from models import Value

class Wal:
    def __init__(self, path):
        self.path = path
        self.f = open(path, "a", encoding="utf-8")

    def append(self, v):
        self.f.write(json.dumps(v.to_dict(), ensure_ascii=False) + "")
        self.f.flush()
        os.fsync(self.f.fileno())

    def close(self):
        self.f.close()

    def clear(self):
        self.f.close()
        open(self.path, "w").close()
        self.f = open(self.path, "a", encoding="utf-8")

    @staticmethod
    def read_all(path):
        if not os.path.exists(path):
            return []
        result = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    result.append(Value.from_dict(json.loads(line)))
        return result
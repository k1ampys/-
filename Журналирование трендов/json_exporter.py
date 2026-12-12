import json
import os
import time

class JsonExporter:
    def __init__(self, out_dir):
        self.out_dir = out_dir
        os.makedirs(out_dir, exist_ok=True)
        self.pending = []

    def add(self, v):
        self.pending.append(v)

    def dump(self):
        if not self.pending:
            return
        path = os.path.join(self.out_dir, "dump_%d.json" % int(time.time() * 1000))
        with open(path, "w", encoding="utf-8") as f:
            json.dump([v.to_dict() for v in self.pending], f,
                      ensure_ascii=False, indent=2)
        self.pending = []
INT = 0
DOUBLE = 1
BOOL = 2
STRING = 3

RAW = 0
TREND = 1

class Value:
    def __init__(self, ts, src_id, obj_id, vtype, kind, value):
        self.ts = ts
        self.src_id = src_id
        self.obj_id = obj_id
        self.vtype = vtype
        self.kind = kind
        self.value = value

    def to_dict(self):
        return {
            "ts": self.ts, "src_id": self.src_id, "obj_id": self.obj_id,
            "vtype": self.vtype, "kind": self.kind, "value": self.value,
        }

    @staticmethod
    def from_dict(d):
        return Value(d["ts"], d["src_id"], d["obj_id"],
                     d["vtype"], d["kind"], d["value"])
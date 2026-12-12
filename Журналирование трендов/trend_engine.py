from models import Value, DOUBLE, TREND

class TrendEngine:
    WINDOW = 10

    def __init__(self):
        self.sums = {}
        self.counts = {}

    def on_raw(self, v):
        if v.vtype != DOUBLE:
            return []
        key = (v.src_id, v.obj_id)
        self.sums[key] = self.sums.get(key, 0.0) + float(v.value)
        self.counts[key] = self.counts.get(key, 0) + 1
        if self.counts[key] >= self.WINDOW:
            avg = self.sums[key] / self.counts[key]
            self.sums[key] = 0.0
            self.counts[key] = 0
            return [Value(v.ts, v.src_id, v.obj_id, DOUBLE, TREND, repr(avg))]
        return []
import random
import time
from models import Value, INT, DOUBLE, BOOL, STRING, RAW

class DataSource:
    OBJECTS = 1000

    def __init__(self, src_id, seed):
        self.src_id = src_id
        rnd = random.Random(seed)
        self.types = [rnd.randint(0, 3) for _ in range(self.OBJECTS)]

    def generate_second(self, rnd):
        count = rnd.randint(100, 600)
        ts = int(time.time() * 1000)
        result = []
        for _ in range(count):
            obj = rnd.randrange(self.OBJECTS)
            vtype = self.types[obj]

            if vtype == INT:
                text = str(rnd.randint(-1_000_000, 1_000_000))
            elif vtype == DOUBLE:
                text = repr(rnd.random() * 1000.0)
            elif vtype == BOOL:
                text = "1" if rnd.randint(0, 1) == 1 else "0"
            else:
                text = "%08x" % rnd.getrandbits(32)

            result.append(Value(ts, self.src_id, obj, vtype, RAW, text))
        return result
import os
import random
import time
from data_source import DataSource
from wal import Wal
from sqlite_store import SqliteStore
from trend_engine import TrendEngine
from json_exporter import JsonExporter
from models import RAW

SOURCES = 4
SECONDS_TO_RUN = 12

def write_to_wal(sources, wals, trend_engine, rnd):
    raw_count = 0
    trend_count = 0
    for src in sources:
        values = src.generate_second(rnd)
        for v in values:
            wals[v.src_id].append(v)
            raw_count += 1
        for v in values:
            for t in trend_engine.on_raw(v):
                wals[t.src_id].append(t)
                trend_count += 1
    return raw_count, trend_count

def read_from_wal(wals, store, exporter):
    all_values = []
    for w in wals:
        all_values.extend(Wal.read_all(w.path))

    raws = [v for v in all_values if v.kind == RAW]
    others = [v for v in all_values if v.kind != RAW]

    if raws:
        store.insert_many(raws)
    for v in others:
        exporter.add(v)

    for w in wals:
        w.clear()

    return len(raws), len(others)


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base, "data")
    os.makedirs(data_dir, exist_ok=True)

    store = SqliteStore(os.path.join(data_dir, "data.db"))
    exporter = JsonExporter(os.path.join(data_dir, "json"))
    trend_engine = TrendEngine()

    wals = [Wal(os.path.join(data_dir, "wal_%d.jsonl" % i))
            for i in range(SOURCES)]
    sources = [DataSource(i, seed=42 + i) for i in range(SOURCES)]

    r_old, o_old = read_from_wal(wals, store, exporter)
    if r_old or o_old:
        print("Восстановлено из журналов: raw=%d, остаток=%d" % (r_old, o_old))

    rnd = random.Random(123)

    print("Старт")
    for second in range(SECONDS_TO_RUN):
        print("Секунда", second + 1)

        raw_n, trend_n = write_to_wal(sources, wals, trend_engine, rnd)
        print("  записано в журнал: raw=%d, trend=%d" % (raw_n, trend_n))

        r, o = read_from_wal(wals, store, exporter)
        print("  разложено: в SQLite=%d, в JSON=%d" % (r, o))

        time.sleep(1)

    exporter.dump()
    for w in wals:
        w.close()
    store.close()

    print("Готово")
    print("SQLite:", os.path.join(data_dir, "data.db"))
    print("JSON:  ", os.path.join(data_dir, "json"))


if __name__ == "__main__":
    main()
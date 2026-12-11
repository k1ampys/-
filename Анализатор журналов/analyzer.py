import sys
import json
import csv
import argparse
from datetime import datetime, timezone

LEVELS = ["TRACE", "DEBUG", "INFO", "WARN", "ERROR"]


def parse_time(text):
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None

def parse_line(line, line_number):
    line = line.strip()
    if not line:
        return None, f"Строка {line_number}: пустая"

    parts = [p.strip() for p in line.split("|")]
    if len(parts) != 5:
        return None, f"Строка {line_number}: нужно 5 частей, а тут {len(parts)}"

    ts_str, level, source, code, message = parts
    ts = parse_time(ts_str)

    if not ts: return None, f"Строка {line_number}: плохая дата '{ts_str}'"
    if level not in LEVELS: return None, f"Строка {line_number}: плохой уровень '{level}'"
    if not source: return None, f"Строка {line_number}: пустой source"
    if not code: return None, f"Строка {line_number}: пустой eventCode"
    if not message: return None, f"Строка {line_number}: пустое сообщение"

    return {"time": ts, "level": level, "source": source, "code": code, "message": message}, None

def check_filter(record, from_time, to_time, level, source):
    if from_time and record["time"] < from_time: return False
    if to_time and record["time"] >= to_time: return False
    if level and record["level"] != level: return False
    if source and record["source"] != source: return False
    return True


def save_file(stats, filepath, fmt):
    if fmt == "json":
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
    else:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Показатель", "Значение"])
            w.writerow(["Всего строк", stats["total"]])
            w.writerow(["Хороших строк", stats["valid"]])
            w.writerow(["Сломанных строк", stats["invalid"]])
            w.writerow(["После фильтра", stats["after_filter"]])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Файл с логами")
    parser.add_argument("--from", dest="from_time", help="Начало")
    parser.add_argument("--to", dest="to_time", help="Конец")
    parser.add_argument("--level", help="Уровень")
    parser.add_argument("--source", help="Источник")
    parser.add_argument("--top", type=int, default=5, help="Топ ошибок")
    parser.add_argument("--format", choices=["json", "csv"], help="Формат")
    parser.add_argument("--output", help="Файл для сохранения")
    args = parser.parse_args()

    f_time = parse_time(args.from_time) if args.from_time else None
    t_time = parse_time(args.to_time) if args.to_time else None
    if args.from_time and not f_time: sys.exit("Ошибка: плохая дата --from")
    if args.to_time and not t_time: sys.exit("Ошибка: плохая дата --to")
    if f_time and t_time and f_time >= t_time: sys.exit("Ошибка: --from больше или равно --to")
    if (args.format and not args.output) or (not args.format and args.output): sys.exit(
        "Ошибка: --format и --output только вместе")

    stats = {
        "total": 0, "valid": 0, "invalid": 0, "after_filter": 0,
        "levels": {}, "sources": {}, "errors": {}, "bad_lines": []
    }

    try:
        with open(args.input, "r", encoding="utf-8") as file:
            for i, line in enumerate(file, start=1):
                stats["total"] += 1
                record, error = parse_line(line, i)

                if error:
                    stats["invalid"] += 1
                    stats["bad_lines"].append(error)
                    continue

                stats["valid"] += 1
                if check_filter(record, f_time, t_time, args.level, args.source):
                    stats["after_filter"] += 1
                    stats["levels"][record["level"]] = stats["levels"].get(record["level"], 0) + 1
                    stats["sources"][record["source"]] = stats["sources"].get(record["source"], 0) + 1
                    if record["level"] == "ERROR":
                        stats["errors"][record["code"]] = stats["errors"].get(record["code"], 0) + 1
    except FileNotFoundError:
        sys.exit(f"Ошибка: файл '{args.input}' не найден")

    top_errors = sorted(stats["errors"].items(), key=lambda x: (-x[1], x[0]))[:args.top]

    print(f"Всего строк:        {stats['total']}")
    print(f"Хороших строк:      {stats['valid']}")
    print(f"Сломанных строк:    {stats['invalid']}")
    print(f"После фильтрации:   {stats['after_filter']}")
    print(f"По уровням:         {stats['levels']}")
    print(f"По источникам:      {stats['sources']}")
    print(f"Топ-{args.top} ошибок:      {top_errors}")

    if stats["bad_lines"]:
        print("Примеры сломанных строк:")
        for bad in stats["bad_lines"][:5]:
            print(f"  {bad}")

    if args.output:
        save_file(stats, args.output, args.format)
        print(f"Файл сохранен: {args.output}")

if __name__ == "__main__":
    main()
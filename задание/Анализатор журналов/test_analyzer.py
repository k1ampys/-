import pytest
import sys
from analyzer import parse_time, parse_line, check_filter, save_file, main
from datetime import datetime, timezone

def test_parse_time():
    assert parse_time("2026-09-01T00:00:00Z") is not None
    assert parse_time("плохая дата") is None

def test_parse_line():
    line = "2026-09-01T00:00:00Z | INFO | auth | E1 | ok"
    rec, err = parse_line(line, 1)
    assert err is None
    assert rec["level"] == "INFO"
    assert "нужно 5 частей" in parse_line("a|b", 1)[1]
    assert "плохая дата" in parse_line("блабла | INFO | s | c | m", 1)[1]
    assert "плохой уровень" in parse_line("2026-09-01T00:00:00Z | BAD | s | c | m", 1)[1]
    assert "пустой source" in parse_line("2026-09-01T00:00:00Z | INFO |  | c | m", 1)[1]
    assert "пустой eventCode" in parse_line("2026-09-01T00:00:00Z | INFO | s |  | m", 1)[1]
    assert "пустое сообщение" in parse_line("2026-09-01T00:00:00Z | INFO | s | c | ", 1)[1]
    assert "пустая" in parse_line("", 1)[1]

def test_check_filter():
    rec = {"time": datetime(2026, 9, 2, 12, 0, 0, tzinfo=timezone.utc), "level": "ERROR", "source": "auth"}
    assert check_filter(rec, datetime(2026, 9, 2, 12, 0, 0, tzinfo=timezone.utc), None, None, None) == True
    assert check_filter(rec, None, datetime(2026, 9, 2, 12, 0, 0, tzinfo=timezone.utc), None, None) == False
    assert check_filter(rec, None, None, "ERROR", "auth") == True
    assert check_filter(rec, None, None, "INFO", "auth") == False

def test_save_file(tmp_path):
    stats = {"total": 10, "valid": 8, "invalid": 2, "after_filter": 5}
    p_json = tmp_path / "out.json"
    p_csv = tmp_path / "out.csv"

    save_file(stats, p_json, "json")
    assert p_json.exists()

    save_file(stats, p_csv, "csv")
    assert "Всего строк,10" in p_csv.read_text(encoding="utf-8")

def test_main_errors(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["analyzer.py", "f.log", "--from", "плохо"])
    with pytest.raises(SystemExit): main()
    monkeypatch.setattr(sys, "argv", ["analyzer.py", "f.log", "--format", "json"])
    with pytest.raises(SystemExit): main()
    monkeypatch.setattr(sys, "argv", ["analyzer.py", "нет_такого.log"])
    with pytest.raises(SystemExit): main()

def test_main_empty_and_broken(tmp_path, monkeypatch, capsys):
    p_empty = tmp_path / "empty.log"
    p_empty.write_text("", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["analyzer.py", str(p_empty)])
    main()
    assert "Всего строк:        0" in capsys.readouterr().out

    p_bad = tmp_path / "bad.log"
    p_bad.write_text("сломано плохо | тут", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["analyzer.py", str(p_bad)])
    main()
    out = capsys.readouterr().out
    assert "Хороших строк:      0" in out
    assert "Сломанных строк:    2" in out

def test_main_big_file(tmp_path, monkeypatch, capsys):
    p = tmp_path / "big.log"
    p.write_text("2026-09-01T00:00:00Z | ERROR | auth | E1 | msg" * 1000, encoding="utf-8")
    out_file = tmp_path / "res.csv"
    monkeypatch.setattr(sys, "argv",
                        ["analyzer.py", str(p), "--top", "1", "--format", "csv", "--output", str(out_file)])
    main()
    assert "Топ-1 ошибок:" in capsys.readouterr().out
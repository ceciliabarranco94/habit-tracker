import json
from datetime import date, timedelta
import tracker


def test_racha_dia_consecutivo(tmp_path, monkeypatch):
    fake_file = tmp_path / "habits_test.json"
    monkeypatch.setattr(tracker, "DATA_FILE", fake_file)

    ayer = (date.today() - timedelta(days=1)).isoformat()
    payload = {
        "habits": [
            {
                "id": 1,
                "name": "Leer",
                "status": "building",
                "streak_days": 3,
                "last_completed": ayer,
            }
        ]
    }
    fake_file.write_text(json.dumps(payload), encoding="utf-8")

    msg = tracker.complete_building_habit(1)

    data = tracker.load_data()
    assert "4 días" in msg
    assert data["habits"][0]["streak_days"] == 4
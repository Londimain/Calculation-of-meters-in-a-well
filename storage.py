"""Хранение записей показаний в readings.json."""

import json
from typing import Any, Dict, List
from pathlib import Path

from config import DataConfig
from paths import APP_DIR


class ReadingStore:
    def __init__(self, data_cfg: DataConfig):
        self.data_cfg = data_cfg
        self.path = Path()
        self.is_network = False
        self.records: List[Dict[str, Any]] = []
        self.update_path()

    def update_path(self) -> None:
        """Обновляет путь к базе данных на основе конфигурации.

        Если custom_path указывает на папку (или не заканчивается на .json),
        к нему автоматически добавляется file_name (по умолчанию readings.json).
        """
        cp = self.data_cfg.custom_path.strip()
        if cp:
            p = Path(cp)
            if p.suffix.lower() == ".json":
                self.path = p
            else:
                self.path = p / self.data_cfg.file_name
            self.is_network = True
        else:
            self.path = APP_DIR / self.data_cfg.file_name
            self.is_network = False

    def load(self) -> List[Dict[str, Any]]:
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    self.records = [
                        r for r in data
                        if isinstance(r, dict)
                        and str(r.get("date", "")).strip()
                        and "main" in r
                    ]
                else:
                    self.records = []
            except Exception:
                self.records = []
        else:
            self.records = []
        return self.records

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(self.records, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except Exception as e:
            print(f"[STORAGE] Ошибка сохранения базы: {e}")

    def recalculate_deltas(self) -> None:
        prev = None
        for r in self.records:
            if prev is None:
                r["main_delta"] = round(r["main"], 2)
                r["du20_delta"] = round(r["du20"], 2)
                r["du80_delta"] = round(r["du80"], 2)
            else:
                r["main_delta"] = round(r["main"] - prev["main"], 2)
                r["du20_delta"] = round(r["du20"] - prev["du20"], 2)
                r["du80_delta"] = round(r["du80"] - prev["du80"], 2)
            prev = r
"""Kivy-приложение «Расчёт счётчиков в колодце»."""

from pathlib import Path

from kivy.app import App
from kivy.core.window import Window
from kivy.clock import Clock

from config import AppConfig
from icon_setup import apply_icon_to_hwnd
from storage import ReadingStore
from ui import RootWidget, load_kv
from updater import check_for_updates
from login import LoginPopup


class MetersApp(App):
    def __init__(self, config: AppConfig, icon_path, **kwargs):
        super().__init__(**kwargs)
        self.app_config = config
        self._icon_path = icon_path

    def build(self):
        # Разворачиваем окно на весь экран сразу при запуске
        Window.maximize()
        
        self.title = self.app_config.window.title
        load_kv()

        print(f"[ICON] ICON_PATH = {self._icon_path}")
        if self._icon_path:
            p = Path(self._icon_path)
            print(f"[ICON] exists = {p.exists()}, "
                  f"size = {p.stat().st_size if p.exists() else 0} bytes")

        if self._icon_path and Path(self._icon_path).exists():
            try:
                Window.set_icon(self._icon_path)
                print("[ICON] Window.set_icon() OK")
            except Exception as e:
                print(f"[ICON] Window.set_icon() FAILED: {e}")

            Clock.schedule_once(
                lambda dt: apply_icon_to_hwnd(
                    self._icon_path, self.app_config.window.title
                ),
                0.3,
            )

        store = ReadingStore(self.app_config.data)
        store.load()

        # Создаем основной интерфейс
        root = RootWidget(store=store, app_config=self.app_config)

        # Проверка обновлений через 2 секунды (после успешного входа)
        Clock.schedule_once(lambda dt: check_for_updates(store, silent=True), 2.0)

        # Показываем окно входа через 0.2 секунды, чтобы основное окно успело прогрузиться
        Clock.schedule_once(lambda dt: LoginPopup().open(), 0.2)

        return root
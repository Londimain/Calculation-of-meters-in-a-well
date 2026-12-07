"""Точка входа приложения «Расчёт счётчиков в колодце»."""

import sys
import ctypes

from config import AppConfig
from icon_setup import resolve_icon, set_app_user_model_id


def check_single_instance():
    """Проверяет, запущена ли уже программа. Если да — показывает окно и завершает работу."""
    # Создаем уникальное имя для нашего приложения
    mutex_name = "Global\\KolodecMeterApp_SingleInstance_Mutex"
    
    # Пытаемся создать мьютекс
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, mutex_name)
    last_error = ctypes.windll.kernel32.GetLastError()
    
    # Код 183 (ERROR_ALREADY_EXISTS) означает, что программа уже запущена
    if last_error == 183:
        # Показываем системное окно с предупреждением
        ctypes.windll.user32.MessageBoxW(
            0, 
            "Программа «Расчёт счётчиков» уже запущена.\n\nПожалуйста, переключитесь на уже открытое окно.", 
            "Программа уже работает", 
            0x40 | 0x0  # 0x40 = Иконка информации, 0x0 = Кнопка ОК
        )
        sys.exit(0)


def main() -> None:
    # Проверяем, не запущена ли программа
    check_single_instance()

    cfg = AppConfig.load()
    icon_path = resolve_icon(cfg.icon)

    # Shell integration (иконка на панели задач Windows)
    set_app_user_model_id(cfg.app_id)

    # Настраиваем Kivy ДО того, как будет создано окно.
    from kivy.config import Config
    Config.set('graphics', 'width', str(cfg.window.width))
    Config.set('graphics', 'height', str(cfg.window.height))
    Config.set('graphics', 'minimum_width', str(cfg.window.min_width))
    Config.set('graphics', 'minimum_height', str(cfg.window.min_height))
    if icon_path:
        Config.set('kivy', 'window_icon', icon_path)

    # Импортируем Kivy-приложение только после настройки Config.
    from app import MetersApp
    MetersApp(config=cfg, icon_path=icon_path).run()


if __name__ == "__main__":
    main()
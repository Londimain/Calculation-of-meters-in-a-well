# ============================================================
#  version.py — единый источник версии приложения.
#
#  Использование в коде:
#      from version import VERSION, APP_TITLE
#
#  ВАЖНО: при изменении VERSION вручную обновите
#  соответствующие значения в version_info.txt,
#  иначе версия .exe в свойствах файла Windows будет отличаться.
# ============================================================

# Идентификатор приложения (используется в SetCurrentProcessExplicitAppUserModelID)
APP_ID = "Kolodec.MeterApp.1"

# Отображаемое название окна
APP_TITLE = "Расчёт счётчиков"

# Человекочитаемое описание
APP_DESCRIPTION = "Расчёт счётчиков в колодце"

# Имя итогового .exe (без расширения)
APP_EXE_NAME = "kolodec"

# Версия (semver)
VERSION = "1.0.0"

# Кортеж из трёх чисел — удобно для сравнения
VERSION_TUPLE = tuple(int(part) for part in VERSION.split("."))

# Кортеж из четырёх чисел — формат PyInstaller (filevers/prodvers)
FILE_VERSION_TUPLE = (VERSION_TUPLE + (0, 0, 0, 0))[:4]

# Строка для отображения в UI
VERSION_STR = VERSION
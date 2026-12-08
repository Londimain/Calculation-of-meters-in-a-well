import os
import json
import subprocess
import tempfile
import shutil
from pathlib import Path
from kivy.app import App
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from kivy.uix.scrollview import ScrollView

from version import VERSION
from storage import ReadingStore
from widgets import HoverButton  # <--- ДОБАВЛЕН ИМПОРТ


def get_network_dir(store: ReadingStore) -> Path:
    """Возвращает папку, где лежит база данных (для поиска version.json)"""
    return store.path.parent


def check_for_updates(store: ReadingStore, silent: bool = False):
    """Проверяет наличие новой версии. silent=True - без окон, если обновлений нет."""
    net_dir = get_network_dir(store)
    json_path = net_dir / "version.json"

    if not json_path.exists():
        if not silent:
            _show_msg("Ошибка", f"Файл version.json не найден в папке:\n{net_dir}")
        return

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        if not silent:
            _show_msg("Ошибка", f"Не удалось прочитать version.json:\n{e}")
        return

    latest_version = data.get("latest_version", "0.0.0")
    download_url = data.get("download_url", "")
    release_notes = data.get("release_notes", "Нет описания.")

    if _is_newer(latest_version, VERSION):
        _show_update_dialog(latest_version, release_notes, download_url, net_dir)
    else:
        if not silent:
            _show_msg("Обновления", "У вас установлена последняя версия программы.")


def _is_newer(latest: str, current: str) -> bool:
    try:
        l_parts = [int(x) for x in latest.split('.')]
        c_parts = [int(x) for x in current.split('.')]
        for l, c in zip(l_parts, c_parts):
            if l > c:
                return True
            if l < c:
                return False
        return len(l_parts) > len(c_parts)
    except Exception:
        return False


def _show_msg(title, text):
    content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
    lbl = Label(text=text, halign='center', valign='middle')
    lbl.bind(size=lambda inst, val: setattr(inst, 'text_size', (val[0], val[1])))
    content.add_widget(lbl)
    
    # Заменили стандартную кнопку на HoverButton
    btn = HoverButton(
        text='OK', 
        size_hint_y=None, 
        height=dp(40),
        normal_color=(0.3, 0.3, 0.3, 1),
        hover_color=(0.4, 0.4, 0.4, 1)
    )
    content.add_widget(btn)
    
    popup = Popup(title=title, content=content, size_hint=(0.6, 0.4))
    btn.bind(on_release=popup.dismiss)
    popup.open()


def _show_update_dialog(latest_version, notes, download_url, net_dir):
    content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
    
    lbl_info = Label(
        text=f"Доступна новая версия: [b]{latest_version}[/b]\n\n"
             f"[b]Что нового:[/b]\n{notes}",
        halign='left', valign='top', markup=True
    )
    lbl_info.bind(size=lambda inst, val: setattr(inst, 'text_size', (val[0], val[1])))
    
    scroll = ScrollView(size_hint_y=1)
    scroll.add_widget(lbl_info)
    content.add_widget(scroll)
    
    btn_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
    
    # Заменили стандартные кнопки на HoverButton
    btn_update = HoverButton(
        text='Обновить сейчас', 
        normal_color=(0.20, 0.50, 0.85, 1),
        hover_color=(0.25, 0.55, 0.90, 1)
    )
    btn_cancel = HoverButton(
        text='Позже', 
        normal_color=(0.75, 0.25, 0.25, 1),
        hover_color=(0.85, 0.35, 0.35, 1)
    )
    
    btn_box.add_widget(btn_update)
    btn_box.add_widget(btn_cancel)
    content.add_widget(btn_box)
    
    popup = Popup(title='Доступно обновление', content=content, size_hint=(0.6, 0.6), auto_dismiss=False)
    
    def do_update(instance):
        popup.dismiss()
        _download_and_run(download_url, net_dir)

    btn_update.bind(on_release=do_update)
    btn_cancel.bind(on_release=popup.dismiss)
    
    popup.open()

def _download_and_run(download_url, net_dir):
    installer_path = net_dir / download_url
    
    if not installer_path.exists():
        _show_msg("Ошибка", f"Файл установщика не найден:\n{installer_path}")
        return
        
    try:
        # Копируем установщик во временную папку, чтобы его можно было запустить
        temp_dir = tempfile.gettempdir()
        temp_installer = os.path.join(temp_dir, download_url)
        shutil.copy2(str(installer_path), temp_installer)
        
        # Показываем сообщение пользователю, что программа закроется
        _show_msg("Обновление", "Программа будет закрыта для установки обновления.\nПосле завершения установки запустите её вручную.")
        
        # Запускаем установщик
        # Флаг shell=True помогает при запуске exe из некоторых сетевых папок
        subprocess.Popen([temp_installer], shell=True)
        
        # Закрываем основное приложение через 1 секунду, 
        # чтобы Popen успел передать управление установщику
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: App.get_running_app().stop(), 1.0)
        
    except Exception as e:
        _show_msg("Ошибка", f"Не удалось запустить обновление:\n{e}")
"""Окно 'О программе' и 'История обновлений'."""

import json
import webbrowser  # <--- ДОБАВЛЕН ИМПОРТ
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

from version import VERSION_STR
from widgets import HoverButton


class AboutPopup(Popup):
    def __init__(self, store, **kwargs):
        super().__init__(**kwargs)
        self.title = 'О программе'
        self.size_hint = (0.85, 0.8)
        self.store = store
        self.show_history = False

        self.content = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))

        # Контейнер для скролла
        self.scroll = ScrollView(size_hint_y=1)
        
        # Обертка для текста, чтобы он прижимался к верху, а не центрировался
        scroll_content = BoxLayout(orientation='vertical', size_hint_y=None)
        scroll_content.bind(minimum_height=scroll_content.setter('height'))

        self.main_text = Label(
            text="",
            halign='left', 
            valign='top', 
            markup=True,
            font_size='15sp',
            size_hint_y=None,
            padding=(dp(10), dp(10))
        )
        
        # Привязки для корректного переноса слов и высоты
        self.main_text.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        self.main_text.bind(texture_size=lambda inst, val: setattr(inst, 'height', val[1]))

        scroll_content.add_widget(self.main_text)
        self.scroll.add_widget(scroll_content)
        self.content.add_widget(self.scroll)

        # Блок кнопок
        btn_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        
        # Новая кнопка Репозитория (Зеленая)
        btn_repo = HoverButton(
            text='Репозиторий',
            normal_color=(0.2, 0.5, 0.3, 1),
            hover_color=(0.3, 0.65, 0.4, 1)
        )
        btn_repo.bind(on_release=self.open_repository)

        # Кнопка Истории обновлений (Фиолетовая)
        self.btn_toggle = HoverButton(
            text='История обновлений',
            normal_color=(0.5, 0.3, 0.6, 1),
            hover_color=(0.65, 0.4, 0.75, 1)
        )
        self.btn_toggle.bind(on_release=self.toggle_view)
        
        btn_update = HoverButton(
            text='Проверить обновление',
            normal_color=(0.20, 0.50, 0.85, 1),
            hover_color=(0.25, 0.55, 0.90, 1)
        )
        btn_update.bind(on_release=self.manual_update_check)
        
        btn_close = HoverButton(
            text='Закрыть',
            normal_color=(0.75, 0.25, 0.25, 1),
            hover_color=(0.85, 0.35, 0.35, 1)
        )
        btn_close.bind(on_release=self.dismiss)

        btn_box.add_widget(btn_repo)
        btn_box.add_widget(self.btn_toggle)
        btn_box.add_widget(btn_update)
        btn_box.add_widget(btn_close)
        self.content.add_widget(btn_box)

        self.update_text()

    def open_repository(self, instance):
        # Открываем ссылку в браузере по умолчанию
        webbrowser.open("https://github.com/Londimain/Calculation-of-meters-in-a-well")

    def manual_update_check(self, instance):
        from updater import check_for_updates
        check_for_updates(self.store, silent=False)

    def update_text(self):
        if self.show_history:
            self.btn_toggle.text = 'О программе'
            self.title = 'История обновлений'
            history_text = ""
            try:
                net_dir = self.store.path.parent
                json_path = net_dir / "version.json"
                if json_path.exists():
                    with open(json_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    history = data.get("history", [])
                    
                    if not history:
                        history_text = "[color=888888]История обновлений пуста.[/color]"
                        
                    for item in history:
                        ver = item.get('version')
                        date = item.get('date', '—')
                        notes = item.get('notes', '')
                        
                        history_text += f"[b][color=ffaa00]Версия {ver}[/color][/b]  [color=aaaaaa]({date})[/color]\n"
                        formatted_notes = notes.replace('\n', '\n    ')
                        history_text += f"    {formatted_notes}\n\n"
                else:
                    history_text = "[color=ff0000]Не удалось найти файл version.json в сетевой папке.[/color]"
            except Exception as e:
                history_text = f"[color=ff0000]Ошибка при чтении истории:\n{e}[/color]"
            
            self.main_text.text = history_text
            self.scroll.scroll_y = 1
        else:
            self.btn_toggle.text = 'История обновлений'
            self.title = 'О программе'
            self.main_text.text = (
                f"[b][color=44aaff]Расчёт счётчиков в колодце[/color][/b]\n\n"
                f"Версия: [b]{VERSION_STR}[/b]\n\n"
                "Программа для учёта и расчёта показаний счётчиков воды в колодце.\n"
                "Позволяет вести историю, рассчитывать дельты и распределять "
                "потребление между ветками.\n\n"
                "[b]Основные возможности:[/b]\n"
                "• Автоматический расчёт дельт (потребления) за период.\n"
                "• Умное распределение расхода по ДУ 20 и ДУ 80 на основе предыдущих показаний.\n"
                "• Ведение локальной или сетевой базы данных (JSON).\n"
                "• Удобный встроенный календарь для выбора даты.\n"
                "• Автоматическая проверка и установка обновлений из сети.\n\n"
                "[b]Разработчик:[/b] Ильенков С.М.\n"
                "[b]Организация:[/b] ОАО «МогНат»\n"
                "[b]Подразделение:[/b] Энергослужба\n\n"
                "[color=aaaaaa]© 2026. Все права защищены.[/color]"
            )
            self.scroll.scroll_y = 1

    def toggle_view(self, instance):
        self.show_history = not self.show_history
        self.update_text()
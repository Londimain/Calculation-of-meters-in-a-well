"""UI: KV-разметка и корневой виджет."""

import calendar
from datetime import datetime

from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import NumericProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.app import App
from kivy.graphics import Color, Rectangle

from config import AppConfig
from calculator import calculate_new_record, fmt, parse_float
from storage import ReadingStore

# Импортируем вынесенные компоненты
from widgets import HoverButton, HoverRow
from about import AboutPopup

KV = """
#:import dp kivy.metrics.dp

<CenteredInput@TextInput>:
    multiline: False
    halign: 'left'
    size_hint_y: None
    height: dp(36)
    pos_hint: {'center_y': 0.5}
    padding: dp(10), dp(10), dp(10), 2
    font_size: '14sp'

<RootWidget>:
    orientation: 'vertical'
    padding: dp(12)
    spacing: dp(8)

    # Шапка с кнопками
    BoxLayout:
        size_hint_y: None
        height: dp(40)
        spacing: dp(10)

        Label:
            text: 'Расчёт счётчиков в колодце'
            font_size: '20sp'
            bold: True
            halign: 'left'
            valign: 'middle'
            text_size: self.size

        HoverButton:
            text: 'Настройки'
            size_hint_x: None
            width: dp(120)
            normal_color: (0.15, 0.45, 0.55, 1)
            hover_color: (0.20, 0.55, 0.65, 1)
            on_release: root.show_settings()

        HoverButton:
            text: 'О программе'
            size_hint_x: None
            width: dp(130)
            normal_color: (0.40, 0.25, 0.55, 1)
            hover_color: (0.50, 0.35, 0.65, 1)
            on_release: root.show_about()

        HoverButton:
            text: 'Выход'
            size_hint_x: None
            width: dp(100)
            normal_color: (0.75, 0.25, 0.25, 1)
            hover_color: (0.85, 0.35, 0.35, 1)
            on_release: root.show_exit_confirm()

    # Статус базы данных
    Label:
        text: root.db_status_text
        size_hint_y: None
        height: dp(20)
        halign: 'left'
        valign: 'middle'
        text_size: self.size
        color: (0.7, 0.7, 0.7, 1)
        font_size: '13sp'
        markup: True

    # Форма ввода данных (сдвинута чуть левее для визуального центра)
    GridLayout:
        cols: 2
        size_hint_x: None
        width: dp(600)
        pos_hint: {'center_x': 0.44}
        size_hint_y: None
        height: dp(200)
        row_default_height: dp(48)
        row_force_default: True
        spacing: dp(10)
        padding: [0, dp(4), 0, dp(4)]

        Label:
            text: 'Дата (ДД.ММ.ГГ):'
            halign: 'right'
            valign: 'middle'
            text_size: self.size
            padding: [0, dp(8), 0, 0]
        HoverButton:
            id: date_input
            text: 'Выберите дату'
            size_hint_y: None
            height: dp(36)
            pos_hint: {'center_y': 0.5}
            font_size: '14sp'
            normal_color: (0.9, 0.9, 0.9, 1)
            hover_color: (0.8, 0.8, 0.8, 1)
            normal_text_color: (0, 0, 0, 1)
            hover_text_color: (0, 0, 0, 1)
            on_release: root.open_date_picker()

        Label:
            text: 'Главный счётчик:'
            halign: 'right'
            valign: 'middle'
            text_size: self.size
            padding: [0, dp(8), 0, 0]
        CenteredInput:
            id: main_input

        Label:
            text: 'ДУ 20:'
            halign: 'right'
            valign: 'middle'
            text_size: self.size
            padding: [0, dp(8), 0, 0]
        CenteredInput:
            id: du20_input

        Label:
            text: 'ДУ 80:'
            halign: 'right'
            valign: 'middle'
            text_size: self.size
            padding: [0, dp(8), 0, 0]
        CenteredInput:
            id: du80_input

    # Отступ между полями ввода и кнопками (увеличен до 35 пикселей)
    Widget:
        size_hint_y: None
        height: dp(35)

    # Кнопки действий (остаются по центру)
    BoxLayout:
        size_hint_y: None
        size_hint_x: None
        width: dp(600)
        pos_hint: {'center_x': 0.5}
        height: dp(48)
        spacing: dp(10)

        Widget:
            size_hint_x: 1

        HoverButton:
            text: 'Рассчитать заново'
            size_hint_x: None
            width: dp(160) if root.cancel_width > 0 else 0
            opacity: 1 if root.cancel_width > 0 else 0
            disabled: root.cancel_width == 0
            normal_color: (0.20, 0.50, 0.85, 1)
            hover_color: (0.25, 0.55, 0.90, 1)
            on_release: root.recalculate_in_edit()

        HoverButton:
            id: save_btn
            text: root.save_btn_text
            size_hint_x: None
            width: dp(220)
            normal_color: (0.20, 0.50, 0.85, 1)
            hover_color: (0.25, 0.55, 0.90, 1)
            on_release: root.calculate()

        HoverButton:
            text: 'Отмена'
            size_hint_x: None
            width: root.cancel_width
            opacity: 1 if root.cancel_width > 0 else 0
            disabled: root.cancel_width == 0
            normal_color: (0.75, 0.25, 0.25, 1)
            hover_color: (0.85, 0.35, 0.35, 1)
            on_release: root.cancel_edit()

        Widget:
            size_hint_x: 1

    Label:
        text: root.result_text
        size_hint_y: None
        height: self.texture_size[1] + dp(8)
        halign: 'left'
        valign: 'top'
        text_size: self.width, None
        markup: True

    Label:
        text: 'История расчётов:'
        size_hint_y: None
        height: dp(32)
        halign: 'left'
        valign: 'bottom'
        text_size: self.size
        font_size: '16sp'
        bold: True
        color: (0.9, 0.9, 0.9, 1)

    # Заголовки колонок (сетка)
    BoxLayout:
        size_hint_y: None
        height: dp(34)
        spacing: dp(1)
        padding: [0, 0, 0, 1]
        canvas.before:
            Color:
                rgba: (0.35, 0.35, 0.35, 1)
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            size_hint_x: 0.4
            canvas.before:
                Color:
                    rgba: (0.22, 0.22, 0.22, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: '№'
                halign: 'center'
                valign: 'middle'
                text_size: self.size
                color: (1.0, 0.8, 0.4, 1)
                font_size: '15sp'
                bold: True
                padding: [0, dp(8), 0, 0]

        BoxLayout:
            size_hint_x: 0.8
            canvas.before:
                Color:
                    rgba: (0.22, 0.22, 0.22, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: 'Дата'
                halign: 'center'
                valign: 'middle'
                text_size: self.size
                color: (1.0, 0.8, 0.4, 1)
                font_size: '15sp'
                bold: True
                padding: [0, dp(8), 0, 0]

        BoxLayout:
            size_hint_x: 1.2
            canvas.before:
                Color:
                    rgba: (0.22, 0.22, 0.22, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: 'Главный'
                halign: 'center'
                valign: 'middle'
                text_size: self.size
                color: (1.0, 0.8, 0.4, 1)
                font_size: '15sp'
                bold: True
                padding: [0, dp(8), 0, 0]

        BoxLayout:
            size_hint_x: 1.0
            canvas.before:
                Color:
                    rgba: (0.22, 0.22, 0.22, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: 'ДУ 20'
                halign: 'center'
                valign: 'middle'
                text_size: self.size
                color: (1.0, 0.8, 0.4, 1)
                font_size: '15sp'
                bold: True
                padding: [0, dp(8), 0, 0]

        BoxLayout:
            size_hint_x: 1.0
            canvas.before:
                Color:
                    rgba: (0.22, 0.22, 0.22, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: 'ДУ 80'
                halign: 'center'
                valign: 'middle'
                text_size: self.size
                color: (1.0, 0.8, 0.4, 1)
                font_size: '15sp'
                bold: True
                padding: [0, dp(8), 0, 0]

        BoxLayout:
            size_hint_x: None
            width: dp(190)
            canvas.before:
                Color:
                    rgba: (0.22, 0.22, 0.22, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: 'Действия'
                halign: 'center'
                valign: 'middle'
                text_size: self.size
                color: (1.0, 0.8, 0.4, 1)
                font_size: '15sp'
                bold: True
                padding: [0, dp(8), 0, 0]

    # Сама таблица
    ScrollView:
        GridLayout:
            id: history_box
            cols: 1
            size_hint_y: None
            height: self.minimum_height
            spacing: 0
            padding: [0, 0, 0, 0]
"""

class ConfirmDeletePopup(Popup):
    def __init__(self, on_confirm, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Подтверждение'
        self.size_hint = (0.7, 0.35)
        self.auto_dismiss = False
        self.on_confirm = on_confirm

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text='Вы уверены, что хотите удалить запись?'))

        btn_grid = GridLayout(cols=3, size_hint_y=None, height=dp(40))
        btn_grid.add_widget(Widget())
        
        btn_box = BoxLayout(spacing=dp(10))
        btn_yes = HoverButton(text='Да, удалить', normal_color=(0.75, 0.25, 0.25, 1), hover_color=(0.85, 0.35, 0.35, 1))
        btn_yes.bind(on_release=self.do_delete)
        btn_no = HoverButton(text='Отмена', normal_color=(0.3, 0.3, 0.3, 1), hover_color=(0.4, 0.4, 0.4, 1))
        btn_no.bind(on_release=self.dismiss)

        btn_box.add_widget(btn_yes)
        btn_box.add_widget(btn_no)
        btn_grid.add_widget(btn_box)
        btn_grid.add_widget(Widget())
        
        content.add_widget(btn_grid)
        self.content = content

    def do_delete(self, instance):
        self.dismiss()
        self.on_confirm()


class ExitPopup(Popup):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Выход'
        self.size_hint = (0.7, 0.35)
        self.auto_dismiss = False

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text='Вы уверены, что хотите выйти из программы?'))

        btn_grid = GridLayout(cols=3, size_hint_y=None, height=dp(40))
        btn_grid.add_widget(Widget())
        
        btn_box = BoxLayout(spacing=dp(10))
        btn_yes = HoverButton(text='Да, выйти', normal_color=(0.75, 0.25, 0.25, 1), hover_color=(0.85, 0.35, 0.35, 1))
        btn_yes.bind(on_release=self.do_exit)
        btn_no = HoverButton(text='Отмена', normal_color=(0.3, 0.3, 0.3, 1), hover_color=(0.4, 0.4, 0.4, 1))
        btn_no.bind(on_release=self.dismiss)

        btn_box.add_widget(btn_yes)
        btn_box.add_widget(btn_no)
        btn_grid.add_widget(btn_box)
        btn_grid.add_widget(Widget())
        
        content.add_widget(btn_grid)
        self.content = content

    def do_exit(self, instance):
        self.dismiss()
        App.get_running_app().stop()


class SettingsPopup(Popup):
    def __init__(self, current_path, on_save, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Настройки базы данных'
        self.size_hint = (0.85, None)
        self.height = dp(340)
        self.auto_dismiss = False
        self.on_save = on_save

        content = BoxLayout(orientation='vertical', padding=[dp(20), dp(30), dp(20), dp(20)], spacing=dp(15))

        info_text = (
            "Укажите путь к папке с базой данных или полный путь к файлу readings.json.\n\n"
            "Если поле оставить пустым, программа будет использовать локальную базу в папке программы."
        )
        
        lbl = Label(
            text=info_text,
            size_hint_y=None,
            halign='center', valign='middle',
            padding=[dp(4), dp(2)]
        )
        lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - dp(8), None)))
        lbl.bind(texture_size=lambda inst, val: setattr(inst, 'height', val[1]))
        
        content.add_widget(lbl)

        self.path_input = TextInput(
            text=current_path, multiline=False,
            size_hint_y=None, height=dp(40),
            halign='left', padding=[dp(10), dp(10)]
        )
        self.path_input.bind(size=lambda inst, val: setattr(inst, 'text_size', (val[0] - dp(20), None)))
        content.add_widget(self.path_input)

        content.add_widget(Widget(size_hint_y=None, height=dp(10)))

        btn_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        btn_save = HoverButton(
            text='Сохранить',
            normal_color=(0.20, 0.50, 0.85, 1),
            hover_color=(0.25, 0.55, 0.90, 1)
        )
        btn_save.bind(on_release=self.save_settings)
        btn_cancel = HoverButton(
            text='Отмена',
            normal_color=(0.75, 0.25, 0.25, 1),
            hover_color=(0.85, 0.35, 0.35, 1)
        )
        btn_cancel.bind(on_release=self.dismiss)

        btn_box.add_widget(btn_save)
        btn_box.add_widget(btn_cancel)
        content.add_widget(btn_box)

        self.content = content

    def save_settings(self, instance):
        new_path = self.path_input.text.strip()
        self.dismiss()
        self.on_save(new_path)


class DatePickerPopup(Popup):
    def __init__(self, callback, current_date, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Выбор даты'
        self.size_hint = (0.5, 0.6)
        self.auto_dismiss = False
        self.callback = callback
        
        self.year = datetime.now().year
        self.month = datetime.now().month
        
        if current_date and current_date != 'Выберите дату':
            try:
                parts = current_date.split('.')
                if len(parts) >= 3:
                    self.month = int(parts[1])
                    self.year = int(parts[2])
                    if self.year < 100:
                        self.year += 2000
            except Exception:
                pass
                
        self.content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        self.build_ui()
        self.update_calendar()

    def build_ui(self):
        # Навигация (месяц/год)
        nav = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        btn_prev = HoverButton(text='<', size_hint_x=None, width=dp(40), normal_color=(0.3, 0.3, 0.3, 1), hover_color=(0.4, 0.4, 0.4, 1))
        btn_prev.bind(on_release=lambda x: self.change_month(-1))
        
        self.lbl_month = Label(text='', bold=True)
        
        btn_next = HoverButton(text='>', size_hint_x=None, width=dp(40), normal_color=(0.3, 0.3, 0.3, 1), hover_color=(0.4, 0.4, 0.4, 1))
        btn_next.bind(on_release=lambda x: self.change_month(1))
        
        nav.add_widget(btn_prev)
        nav.add_widget(self.lbl_month)
        nav.add_widget(btn_next)
        self.content.add_widget(nav)
        
        # Дни недели
        wd_box = GridLayout(cols=7, size_hint_y=None, height=dp(30))
        for wd in ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']:
            wd_box.add_widget(Label(text=wd, bold=True, color=(0.7, 0.7, 0.7, 1)))
        self.content.add_widget(wd_box)
        
        # Сетка дней
        self.grid_days = GridLayout(cols=7)
        self.content.add_widget(self.grid_days)
        
        # Кнопка отмены
        btn_cancel = HoverButton(text='Отмена', size_hint_y=None, height=dp(40), normal_color=(0.75, 0.25, 0.25, 1), hover_color=(0.85, 0.35, 0.35, 1))
        btn_cancel.bind(on_release=self.dismiss)
        self.content.add_widget(btn_cancel)

    def change_month(self, delta):
        self.month += delta
        if self.month > 12:
            self.month = 1
            self.year += 1
        elif self.month < 1:
            self.month = 12
            self.year -= 1
        self.update_calendar()

    def update_calendar(self):
        months = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        self.lbl_month.text = f"{months[self.month - 1]} {self.year}"
        self.grid_days.clear_widgets()
        
        cal = calendar.monthcalendar(self.year, self.month)
        for week in cal:
            for day in week:
                if day == 0:
                    self.grid_days.add_widget(Widget())
                else:
                    btn = HoverButton(text=str(day), normal_color=(0.22, 0.22, 0.22, 1), hover_color=(0.3, 0.5, 0.8, 1))
                    year_str = str(self.year)[2:]
                    date_str = f"{day}.{self.month}.{year_str}"
                    btn.bind(on_release=lambda x, d=date_str: self.select_date(d))
                    self.grid_days.add_widget(btn)

    def select_date(self, date_str):
        self.callback(date_str)
        self.dismiss()


def load_kv() -> None:
    Builder.load_string(KV)


class RootWidget(BoxLayout):
    result_text = StringProperty("")
    save_btn_text = StringProperty("Рассчитать и сохранить")
    editing_index = NumericProperty(None, allownone=True)
    cancel_width = NumericProperty(0)
    db_status_text = StringProperty("")

    def __init__(self, store: ReadingStore, app_config: AppConfig, **kwargs):
        super().__init__(**kwargs)
        self.store = store
        self.app_config = app_config
        self.update_db_status()
        self.update_history()

    @property
    def records(self):
        return self.store.records

    def update_db_status(self):
        if self.store.is_network:
            self.db_status_text = "База данных: [color=00ff00]Сетевая[/color]"
        else:
            self.db_status_text = "База данных: [color=ff0000]Локальная[/color]"

    def show_settings(self):
        SettingsPopup(
            current_path=self.app_config.data.custom_path,
            on_save=self.save_settings
        ).open()

    def save_settings(self, new_path: str):
        self.app_config.data.custom_path = new_path
        self.app_config.save()
        self.store.update_path()
        self.store.load()
        self.update_db_status()
        self.update_history()
        self.result_text = "[color=008800]Настройки сохранены. База данных перезагружена.[/color]"

    def show_about(self):
        AboutPopup(store=self.store).open()

    def show_exit_confirm(self):
        ExitPopup().open()

    def update_history(self):
        box = self.ids.history_box
        box.clear_widgets()
        
        valid_records = []
        for idx, r in enumerate(self.records):
            if not isinstance(r, dict):
                continue
            if not str(r.get("date", "")).strip():
                continue
            if r.get("main") is None:
                continue
            valid_records.append((idx, r))

        if not valid_records:
            box.add_widget(Label(text="Записей пока нет", color=(0.6, 0.6, 0.6, 1),
                                 size_hint_y=None, height=dp(40)))
            return

        bg_color = (0.22, 0.22, 0.22, 1)
        grid_color = (0.35, 0.35, 0.35, 1)

        for i, (real_index, r) in enumerate(reversed(valid_records)):
            row = HoverRow(size_hint_y=None, height=dp(32), orientation='horizontal',
                           spacing=dp(1), padding=[0, 0, 0, 1])

            with row.canvas.before:
                Color(*grid_color)
                rect_bg = Rectangle(pos=row.pos, size=row.size)
            row.bind(pos=lambda inst, val, rect=rect_bg: setattr(rect, 'pos', val),
                     size=lambda inst, val, rect=rect_bg: setattr(rect, 'size', val))

            def make_cell(text, sx=1.0):
                cell = BoxLayout(size_hint_x=sx, size_hint_y=1, orientation='horizontal')
                with cell.canvas.before:
                    cell.bg_color_inst = Color(*bg_color)
                    cell.bg_rect = Rectangle(pos=cell.pos, size=cell.size)
                cell.bind(pos=lambda inst, val, rect=cell.bg_rect: setattr(rect, 'pos', val),
                          size=lambda inst, val, rect=cell.bg_rect: setattr(rect, 'size', val))

                cell.add_widget(Widget(size_hint_x=None, width=dp(12)))

                lbl = Label(text=text, halign='left', valign='middle',
                            color=(1, 1, 1, 1), markup=True, font_size='14sp')
                lbl.bind(size=lambda inst, val: setattr(inst, 'text_size', (val[0], val[1])))
                cell.add_widget(lbl)
                return cell

            txt_date = r['date']
            txt_main = f"{fmt(r['main'])}   [color=aaaaaa][size=11sp](+{fmt(r.get('main_delta', 0))})[/size][/color]"
            txt_du20 = f"{fmt(r['du20'])}   [color=aaaaaa][size=11sp](+{fmt(r.get('du20_delta', 0))})[/size][/color]"
            txt_du80 = f"{fmt(r['du80'])}   [color=aaaaaa][size=11sp](+{fmt(r.get('du80_delta', 0))})[/size][/color]"

            # Ячейка с номером записи
            cell_num = BoxLayout(size_hint_x=0.4, size_hint_y=1, orientation='horizontal')
            with cell_num.canvas.before:
                cell_num.bg_color_inst = Color(*bg_color)
                cell_num.bg_rect = Rectangle(pos=cell_num.pos, size=cell_num.size)
            cell_num.bind(pos=lambda inst, val, rect=cell_num.bg_rect: setattr(rect, 'pos', val),
                          size=lambda inst, val, rect=cell_num.bg_rect: setattr(rect, 'size', val))
            
            lbl_num = Label(text=str(real_index + 1), halign='center', valign='middle',
                            color=(1, 1, 1, 1), font_size='14sp')
            lbl_num.bind(size=lambda inst, val: setattr(inst, 'text_size', (val[0], val[1])))
            cell_num.add_widget(lbl_num)

            row.add_widget(cell_num)
            row.add_widget(make_cell(txt_date, 0.8))
            row.add_widget(make_cell(txt_main, 1.2))
            row.add_widget(make_cell(txt_du20, 1.0))
            row.add_widget(make_cell(txt_du80, 1.0))

            btn_box = BoxLayout(size_hint_x=None, width=dp(190), size_hint_y=1, spacing=dp(6), padding=[dp(6), dp(4)])
            with btn_box.canvas.before:
                btn_box.bg_color_inst = Color(*bg_color)
                btn_box.bg_rect = Rectangle(pos=btn_box.pos, size=btn_box.size)
            btn_box.bind(pos=lambda inst, val, rect=btn_box.bg_rect: setattr(rect, 'pos', val),
                         size=lambda inst, val, rect=btn_box.bg_rect: setattr(rect, 'size', val))

            btn_edit = HoverButton(
                text='Изменить', size_hint_x=1, font_size='13sp',
                normal_color=(0.20, 0.50, 0.85, 1),
                hover_color=(0.25, 0.55, 0.90, 1)
            )
            btn_edit.bind(on_release=lambda *a, idx=real_index: self.start_edit(idx))

            btn_del = HoverButton(
                text='Удалить', size_hint_x=1, font_size='13sp',
                normal_color=(0.75, 0.25, 0.25, 1),
                hover_color=(0.85, 0.35, 0.35, 1)
            )
            btn_del.bind(on_release=lambda *a, idx=real_index: self.confirm_delete(idx))

            btn_box.add_widget(btn_edit)
            btn_box.add_widget(btn_del)
            row.add_widget(btn_box)

            box.add_widget(row)

    def confirm_delete(self, index):
        ConfirmDeletePopup(
            on_confirm=lambda: self.delete_record(index)
        ).open()

    def open_date_picker(self):
        DatePickerPopup(
            callback=self.set_date_from_calendar,
            current_date=self.ids.date_input.text
        ).open()

    def set_date_from_calendar(self, date_str):
        self.ids.date_input.text = date_str

    def start_edit(self, index):
        r = self.records[index]
        self.editing_index = index
        self.cancel_width = dp(140)
        self.ids.date_input.text = r['date']
        self.ids.main_input.text = fmt(r['main'])
        self.ids.du20_input.text = fmt(r['du20'])
        self.ids.du80_input.text = fmt(r['du80'])
        self.save_btn_text = "Сохранить изменения"
        self.result_text = (
            f"[color=4488ff]Редактирование записи №{index + 1} ({r['date']}). "
            f"Измените поля и нажмите «Сохранить изменения».[/color]"
        )

    def cancel_edit(self):
        self.editing_index = None
        self.cancel_width = 0
        self.save_btn_text = "Рассчитать и сохранить"
        self.result_text = ""
        self.ids.date_input.text = "Выберите дату"
        self.ids.main_input.text = ""
        self.ids.du20_input.text = ""
        self.ids.du80_input.text = ""

    def delete_record(self, index):
        del self.records[index]
        self.store.recalculate_deltas()
        self.store.save()
        self.update_history()
        self.result_text = "[color=008800]Запись удалена.[/color]"

    def recalculate_in_edit(self):
        main = parse_float(self.ids.main_input.text)
        if main is None:
            self.result_text = "[color=ff0000]Укажите показание главного счётчика.[/color]"
            return

        idx = self.editing_index
        prev = self.records[idx - 1] if idx > 0 else None

        du20 = parse_float(self.ids.du20_input.text)
        du80 = parse_float(self.ids.du80_input.text)

        if prev is None:
            self.result_text = ("[color=ff0000]Для первой записи нельзя автоматически "
                                "пересчитать ДУ. Заполните их вручную.[/color]")
            return

        main_delta = main - prev['main']
        if main_delta < 0:
            self.result_text = "[color=ff0000]Главный счётчик меньше предыдущего.[/color]"
            return

        if du20 is None and du80 is None:
            p20 = prev.get("du20_delta", prev["du20"])
            p80 = prev.get("du80_delta", prev["du80"])
            s = p20 + p80
            k20, k80 = (p20 / s, p80 / s) if s > 0 else (0.5, 0.5)
            new_du20 = prev['du20'] + main_delta * k20
            new_du80 = prev['du80'] + main_delta * k80
        elif du20 is not None and du80 is not None:
            du20_delta = du20 - prev['du20']
            du80_delta = du80 - prev['du80']
            total_du = du20_delta + du80_delta
            
            if total_du <= 0:
                p20 = prev.get("du20_delta", prev["du20"])
                p80 = prev.get("du80_delta", prev["du80"])
                s = p20 + p80
                k20, k80 = (p20 / s, p80 / s) if s > 0 else (0.5, 0.5)
            else:
                k20 = du20_delta / total_du
                k80 = du80_delta / total_du
                
            new_du20 = prev['du20'] + main_delta * k20
            new_du80 = prev['du80'] + main_delta * k80
        elif du20 is not None:
            du20_delta = du20 - prev['du20']
            du80_delta = main_delta - du20_delta
            new_du20 = du20
            new_du80 = prev['du80'] + du80_delta
        else:
            du80_delta = du80 - prev['du80']
            du20_delta = main_delta - du80_delta
            new_du80 = du80
            new_du20 = prev['du20'] + du20_delta

        self.ids.du20_input.text = fmt(new_du20)
        self.ids.du80_input.text = fmt(new_du80)
        
        self.result_text = (
            f"[color=4488ff]Пересчитано: ДУ20 = [b]{fmt(new_du20)}[/b], "
            f"ДУ80 = [b]{fmt(new_du80)}[/b]. "
            f"Нажмите «Сохранить изменения».[/color]"
        )
        
    def calculate(self):
        date = self.ids.date_input.text.strip()
        main = parse_float(self.ids.main_input.text)
        du20 = parse_float(self.ids.du20_input.text)
        du80 = parse_float(self.ids.du80_input.text)

        if not date or date == 'Выберите дату':
            self.result_text = "[color=ff0000]Укажите дату.[/color]"
            return
        if main is None:
            self.result_text = ("[color=ff0000]Укажите показание "
                                "главного счётчика.[/color]")
            return

        if self.editing_index is not None:
            if du20 is None or du80 is None:
                self.result_text = ("[color=ff0000]При редактировании "
                                    "укажите оба значения ДУ20 и ДУ80.[/color]")
                return
            self.records[self.editing_index] = {
                "date": date,
                "main": round(main, 2),
                "du20": round(du20, 2),
                "du80": round(du80, 2),
            }
            self.store.recalculate_deltas()
            self.store.save()
            self.editing_index = None
            self.cancel_width = 0
            self.save_btn_text = "Рассчитать и сохранить"
            self.ids.date_input.text = "Выберите дату"
            self.ids.main_input.text = ""
            self.ids.du20_input.text = ""
            self.ids.du80_input.text = ""
            self.update_history()
            self.result_text = "[color=008800]Изменения сохранены.[/color]"
            return

        prev = self.records[-1] if self.records else None
        res = calculate_new_record(date, main, du20, du80, prev)
        self.result_text = res.message
        if not res.ok:
            return

        self.records.append(res.record)
        self.store.save()
        self.update_history()
        self.ids.date_input.text = "Выберите дату"
        self.ids.main_input.text = ""
        self.ids.du20_input.text = ""
        self.ids.du80_input.text = ""
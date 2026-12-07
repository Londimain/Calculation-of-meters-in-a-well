"""Окно авторизации при запуске программы."""

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.clock import Clock  # <--- ДОБАВЛЕН ИМПОРТ

from widgets import HoverButton


class LoginPopup(Popup):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Вход в программу'
        self.size_hint = (0.4, 0.35)
        self.auto_dismiss = False
        self.success = False

        self.content = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))

        self.content.add_widget(Label(text="Введите пароль для доступа:", size_hint_y=None, height=dp(30)))

        self.pwd_input = TextInput(
            password=True, 
            multiline=False, 
            size_hint_y=None, 
            height=dp(40),
            padding=[dp(10), dp(10)]
        )
        self.pwd_input.bind(on_text_validate=self.check_password)
        self.content.add_widget(self.pwd_input)

        self.error_lbl = Label(text="", color=(1, 0, 0, 1), size_hint_y=None, height=dp(20))
        self.content.add_widget(self.error_lbl)

        btn_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))

        btn_login = HoverButton(
            text='Войти', 
            normal_color=(0.20, 0.50, 0.85, 1), 
            hover_color=(0.25, 0.55, 0.90, 1)
        )
        btn_login.bind(on_release=self.check_password)

        btn_exit = HoverButton(
            text='Выход', 
            normal_color=(0.75, 0.25, 0.25, 1), 
            hover_color=(0.85, 0.35, 0.35, 1)
        )
        btn_exit.bind(on_release=self.exit_app)

        btn_box.add_widget(btn_login)
        btn_box.add_widget(btn_exit)
        self.content.add_widget(btn_box)

        # Привязываем событие открытия окна к функции установки фокуса
        self.bind(on_open=self.on_open_popup)

    def on_open_popup(self, instance):
        # Задержка 0.2 сек, чтобы анимация открытия завершилась и фокус не потерялся
        Clock.schedule_once(lambda dt: setattr(self.pwd_input, 'focus', True), 0.2)

    def check_password(self, instance):
        if self.pwd_input.text == "1111":
            self.success = True
            self.dismiss()
        else:
            self.error_lbl.text = "Неверный пароль!"
            self.pwd_input.text = ""
            self.pwd_input.focus = True

    def exit_app(self, instance):
        self.success = False
        self.dismiss()

    def on_dismiss(self):
        # Если окно закрыто (например, клавишей Esc) и пароль не введен - закрываем программу
        if not self.success:
            App.get_running_app().stop()
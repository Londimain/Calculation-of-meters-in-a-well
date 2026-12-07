"""Общие визуальные компоненты (кнопки, строки таблицы)."""

from kivy.properties import ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.core.window import Window


class HoverButton(Button):
    normal_color = ListProperty([0, 0, 0, 1])
    hover_color = ListProperty([0, 0, 0, 1])
    normal_text_color = ListProperty([1, 1, 1, 1])
    hover_text_color = ListProperty([0, 0, 0, 1])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = self.normal_color
        self.color = self.normal_text_color
        self._is_hovered = False
        
        self.bind(normal_color=self._on_normal_color)
        self.bind(normal_text_color=self._on_normal_text_color)
        Window.fbind('mouse_pos', self.on_mouse_pos)

    def _on_normal_color(self, instance, value):
        if not self._is_hovered:
            self.background_color = value

    def _on_normal_text_color(self, instance, value):
        if not self._is_hovered:
            self.color = value

    def on_mouse_pos(self, window, pos):
        if not self.get_root_window() or self.disabled or self.parent is None:
            return

        inside = self.collide_point(*self.to_widget(*pos))

        if inside == self._is_hovered:
            return
            
        self._is_hovered = inside
        if inside:
            self.background_color = self.hover_color
            self.color = self.hover_text_color
        else:
            self.background_color = self.normal_color
            self.color = self.normal_text_color


class HoverRow(BoxLayout):
    bg_color = ListProperty([0.22, 0.22, 0.22, 1])
    hover_color = ListProperty([0.30, 0.30, 0.30, 1])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._is_hovered = False
        Window.fbind('mouse_pos', self.on_mouse_pos)

    def on_mouse_pos(self, window, pos):
        if not self.get_root_window() or self.parent is None:
            return

        inside = self.collide_point(*self.to_widget(*pos))

        if inside == self._is_hovered:
            return
            
        self._is_hovered = inside
        self._set_bg(self.hover_color if inside else self.bg_color)

    def _set_bg(self, color):
        for child in self.children:
            if hasattr(child, 'bg_color_inst'):
                child.bg_color_inst.rgba = color
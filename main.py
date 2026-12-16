import json
import os
import threading
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty, ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import get_color_from_hex

KV = r"""
<ChatBubble@Label>:
    size_hint_y: None
    text_size: self.width - dp(20), None
    height: self.texture_size[1] + dp(22)
    padding: dp(10), dp(10)
    halign: 'left'
    valign: 'middle'
    color: 1,1,1,1
    canvas.before:
        Color:
            rgba: (0.20, 0.13, 0.34, 1) if self.text.startswith('Вы:') else (0.10, 0.14, 0.22, 1)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [12]

<Root>:
    orientation: 'vertical'
    spacing: dp(8)
    padding: dp(12)
    canvas.before:
        Color:
            rgba: 0.035, 0.035, 0.065, 1
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(48)
        Label:
            text: '[b]NEONDEVAI[/b]'
            markup: True
            font_size: '23sp'
            color: 0.72, 0.55, 1, 1
            halign: 'left'
        Label:
            text: 'AI HUB'
            font_size: '12sp'
            color: 0.45, 0.85, 1, 1
            size_hint_x: .3
    Label:
        text: 'Выбери модель'
        size_hint_y: None
        height: dp(22)
        color: .75,.78,.9,1
        halign: 'left'
    Spinner:
        id: model
        text: 'DeepSeek'
        values: ('DeepSeek', 'ChatGPT', 'Gemini', 'Claude', 'Grok', 'Qwen', 'Mistral')
        size_hint_y: None
        height: dp(48)
        background_normal: ''
        background_color: .17,.12,.28,1
        color: 1,1,1,1
    ScrollView:
        do_scroll_x: False
        bar_width: dp(4)
        GridLayout:
            id: messages
            cols: 1
            spacing: dp(8)
            size_hint_y: None
            height: self.minimum_height
            padding: 0, dp(4)
    Label:
        id: status
        text: 'Укажи адрес своего API-сервера в настройках ниже.'
        size_hint_y: None
        height: dp(36)
        color: .65,.72,.85,1
        font_size: '12sp'
    TextInput:
        id: server
        hint_text: 'Адрес API-сервера, например https://your-server.example'
        text: ''
        multiline: False
        size_hint_y: None
        height: dp(46)
        background_color: .09,.10,.16,1
        foreground_color: 1,1,1,1
        hint_text_color: .55,.58,.68,1
        cursor_color: .7,.5,1,1
        padding: dp(12), dp(12)
    BoxLayout:
        size_hint_y: None
        height: dp(54)
        spacing: dp(8)
        TextInput:
            id: prompt
            hint_text: 'Напиши сообщение...'
            multiline: False
            background_color: .09,.10,.16,1
            foreground_color: 1,1,1,1
            hint_text_color: .55,.58,.68,1
            cursor_color: .7,.5,1,1
            padding: dp(12), dp(15)
            on_text_validate: root.send_message()
        Button:
            text: '➤'
            size_hint_x: .20
            background_normal: ''
            background_color: .42,.24,.75,1
            on_release: root.send_message()
"""

class Root(BoxLayout):
    history = []

    def add_bubble(self, text):
        from kivy.factory import Factory
        bubble = Factory.ChatBubble(text=text)
        self.ids.messages.add_widget(bubble)
        Clock.schedule_once(lambda dt: setattr(self.ids.messages.parent, 'scroll_y', 0), 0.1)

    def send_message(self):
        prompt = self.ids.prompt.text.strip()
        server = self.ids.server.text.strip().rstrip('/')
        model = self.ids.model.text
        if not prompt:
            return
        if not server:
            self.ids.status.text = 'Сначала укажи адрес своего API-сервера.'
            return
        self.ids.prompt.text = ''
        self.add_bubble('Вы: ' + prompt)
        self.history.append({'role': 'user', 'content': prompt})
        self.ids.status.text = 'Отправляю запрос...'
        threading.Thread(target=self._request, args=(server, model), daemon=True).start()

    def _request(self, server, model):
        try:
            payload = json.dumps({
                'model': model,
                'messages': self.history[-20:]
            }).encode('utf-8')
            req = Request(server + '/chat', data=payload,
                          headers={'Content-Type': 'application/json'}, method='POST')
            with urlopen(req, timeout=90) as response:
                data = json.loads(response.read().decode('utf-8'))
            answer = data.get('reply', 'Сервер не вернул ответ.')
            self.history.append({'role': 'assistant', 'content': answer})
            Clock.schedule_once(lambda dt: self._show_answer(answer), 0)
        except HTTPError as e:
            detail = e.read().decode('utf-8', errors='replace')[:500]
            Clock.schedule_once(lambda dt: self._show_error(f'Ошибка сервера {e.code}: {detail}'), 0)
        except (URLError, TimeoutError, ValueError) as e:
            Clock.schedule_once(lambda dt: self._show_error(f'Не удалось подключиться: {e}'), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: self._show_error(f'Ошибка: {e}'), 0)

    def _show_answer(self, answer):
        self.add_bubble('NEONDEVAI: ' + answer)
        self.ids.status.text = 'Готово'

    def _show_error(self, error):
        self.ids.status.text = error

class NeonDevAIApp(App):
    def build(self):
        Builder.load_string(KV)
        return Root()

if __name__ == '__main__':
    NeonDevAIApp().run()

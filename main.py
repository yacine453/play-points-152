import json
import os
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

Window.clearcolor = (0.055, 0.075, 0.11, 1)


def now_text():
    return datetime.now().strftime('%Y-%m-%d %H:%M')


class WeeklyRewardsTracker(App):
    def build(self):
        self.title = 'Weekly Rewards Tracker'
        self.data_path = os.path.join(self.user_data_dir, 'accounts.json')
        self.accounts = self.load_accounts()

        root = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(9))
        root.add_widget(Label(
            text='WEEKLY REWARDS', font_size='22sp', bold=True,
            size_hint_y=None, height=dp(42), color=(0.35, 0.68, 1, 1)
        ))
        root.add_widget(Label(
            text='متابعة الحسابات والمكافآت يدوياً', font_size='14sp',
            size_hint_y=None, height=dp(28), color=(0.78, 0.83, 0.92, 1)
        ))

        actions = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        add_btn = self.make_button('+ إضافة حساب', (0.12, 0.43, 0.78, 1))
        add_btn.bind(on_release=lambda *_: self.account_popup())
        actions.add_widget(add_btn)
        root.add_widget(actions)

        scroll = ScrollView()
        self.rows = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8), padding=(0, dp(4)))
        self.rows.bind(minimum_height=self.rows.setter('height'))
        scroll.add_widget(self.rows)
        root.add_widget(scroll)

        self.status = Label(
            text='أضف حساباً مستعاراً للبدء.', size_hint_y=None, height=dp(65),
            color=(0.85, 0.89, 0.96, 1), halign='center', valign='middle'
        )
        self.status.bind(size=self.status.setter('text_size'))
        root.add_widget(self.status)

        self.refresh()
        return root

    def make_button(self, text, color, width=None):
        btn = Button(text=text, background_normal='', background_color=color,
                     color=(1, 1, 1, 1), size_hint_x=1 if width is None else None)
        if width is not None:
            btn.size_hint_x = None
            btn.width = dp(width)
        return btn

    def load_accounts(self):
        try:
            with open(self.data_path, 'r', encoding='utf-8') as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                clean = {}
                for name, value in raw.items():
                    if isinstance(value, dict):
                        clean[str(name)] = {
                            'balance': max(0, int(value.get('balance', 0))),
                            'last_reward': max(0, int(value.get('last_reward', 0))),
                            'last_claim': str(value.get('last_claim', 'لم يُسجل بعد')),
                            'history': value.get('history', []) if isinstance(value.get('history', []), list) else [],
                        }
                return clean
        except (OSError, ValueError, TypeError):
            pass
        return {}

    def save(self):
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        temp = self.data_path + '.tmp'
        with open(temp, 'w', encoding='utf-8') as f:
            json.dump(self.accounts, f, ensure_ascii=False, indent=2)
        os.replace(temp, self.data_path)

    def refresh(self):
        self.rows.clear_widgets()
        if not self.accounts:
            self.rows.add_widget(Label(text='لا توجد حسابات محفوظة حالياً.', size_hint_y=None,
                                       height=dp(70), color=(0.7, 0.76, 0.86, 1)))
            return
        for alias, data in self.accounts.items():
            card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(142),
                             padding=dp(8), spacing=dp(5))
            card.add_widget(Label(
                text=f"{alias}    |    الرصيد: {data['balance']} نقطة",
                size_hint_y=None, height=dp(30), bold=True, color=(1, 1, 1, 1),
                halign='left', valign='middle'
            ))
            card.add_widget(Label(
                text=f"آخر مكافأة مسجلة: {data['last_reward']} نقطة\nالتاريخ: {data['last_claim']}",
                size_hint_y=None, height=dp(42), color=(0.75, 0.82, 0.92, 1),
                halign='left', valign='middle'
            ))
            controls = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(5))
            claim = self.make_button('تسجيل مكافأة', (0.12, 0.58, 0.34, 1))
            claim.bind(on_release=lambda _b, a=alias: self.reward_popup(a))
            balance = self.make_button('تحديث الرصيد', (0.14, 0.40, 0.68, 1))
            balance.bind(on_release=lambda _b, a=alias: self.balance_popup(a))
            edit = self.make_button('تعديل', (0.38, 0.40, 0.48, 1), 66)
            edit.bind(on_release=lambda _b, a=alias: self.account_popup(a))
            delete = self.make_button('حذف', (0.68, 0.20, 0.22, 1), 58)
            delete.bind(on_release=lambda _b, a=alias: self.delete_account(a))
            controls.add_widget(claim)
            controls.add_widget(balance)
            controls.add_widget(edit)
            controls.add_widget(delete)
            card.add_widget(controls)
            self.rows.add_widget(card)

    def account_popup(self, old_name=None):
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        name = TextInput(text=old_name or '', hint_text='اسم مستعار للحساب', multiline=False,
                         size_hint_y=None, height=dp(46))
        content.add_widget(name)
        buttons = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        save = self.make_button('حفظ', (0.12, 0.55, 0.32, 1))
        cancel = self.make_button('إلغاء', (0.38, 0.40, 0.48, 1))
        buttons.add_widget(save); buttons.add_widget(cancel); content.add_widget(buttons)
        popup = Popup(title='بيانات الحساب', content=content, size_hint=(0.9, 0.36), auto_dismiss=False)
        def do_save(*_):
            new_name = name.text.strip()
            if not new_name:
                self.status.text = 'اكتب اسماً مستعاراً.'
                return
            if new_name != old_name and new_name in self.accounts:
                self.status.text = 'هذا الاسم مستخدم بالفعل.'
                return
            if old_name:
                self.accounts[new_name] = self.accounts.pop(old_name)
                self.status.text = 'تم تحديث اسم الحساب.'
            else:
                self.accounts[new_name] = {'balance': 0, 'last_reward': 0,
                                           'last_claim': 'لم يُسجل بعد', 'history': []}
                self.status.text = 'تمت إضافة الحساب.'
            self.save(); self.refresh(); popup.dismiss()
        save.bind(on_release=do_save); cancel.bind(on_release=popup.dismiss)
        popup.open()

    def number_popup(self, title, hint, callback):
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        field = TextInput(hint_text=hint, multiline=False, input_filter='int',
                          size_hint_y=None, height=dp(46))
        content.add_widget(field)
        buttons = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        ok = self.make_button('تأكيد', (0.12, 0.55, 0.32, 1))
        cancel = self.make_button('إلغاء', (0.38, 0.40, 0.48, 1))
        buttons.add_widget(ok); buttons.add_widget(cancel); content.add_widget(buttons)
        popup = Popup(title=title, content=content, size_hint=(0.9, 0.36), auto_dismiss=False)
        def submit(*_):
            try:
                value = int(field.text)
                if value < 0: raise ValueError()
            except ValueError:
                self.status.text = 'أدخل رقماً صحيحاً موجباً أو صفراً.'
                return
            callback(value); popup.dismiss()
        ok.bind(on_release=submit); cancel.bind(on_release=popup.dismiss)
        popup.open()

    def reward_popup(self, alias):
        def record(points):
            item = self.accounts[alias]
            item['last_reward'] = points
            item['last_claim'] = now_text()
            item['balance'] += points
            item.setdefault('history', []).append({'date': item['last_claim'], 'points': points})
            item['history'] = item['history'][-50:]
            self.save(); self.refresh()
            self.status.text = f'تم تسجيل {points} نقطة للحساب {alias}. هذا تسجيل يدوي وليس تحققاً من Google.'
        self.number_popup('تسجيل المكافأة', 'عدد النقاط التي ظهرت في حسابك', record)

    def balance_popup(self, alias):
        def update(value):
            self.accounts[alias]['balance'] = value
            self.save(); self.refresh()
            self.status.text = f'تم تحديث الرصيد المسجل للحساب {alias}.'
        self.number_popup('تحديث الرصيد', 'الرصيد الحالي في Google Play Points', update)

    def delete_account(self, alias):
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        content.add_widget(Label(text=f'هل تريد حذف {alias} وسجلّه المحلي؟'))
        buttons = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        yes = self.make_button('حذف', (0.68, 0.20, 0.22, 1))
        no = self.make_button('إلغاء', (0.38, 0.40, 0.48, 1))
        buttons.add_widget(yes); buttons.add_widget(no); content.add_widget(buttons)
        popup = Popup(title='تأكيد الحذف', content=content, size_hint=(0.9, 0.32))
        def remove(*_):
            self.accounts.pop(alias, None); self.save(); self.refresh()
            self.status.text = f'تم حذف {alias} من التطبيق.'
            popup.dismiss()
        yes.bind(on_release=remove); no.bind(on_release=popup.dismiss); popup.open()


if __name__ == '__main__':
    WeeklyRewardsTracker().run()

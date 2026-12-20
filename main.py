import json, os, webbrowser
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

Window.clearcolor=(0.07,0.09,0.13,1)
REWARDS_URL="https://play.google.com/store/points/perks"

class WeeklyPointsApp(App):
    # Manual tracker only: never requests or stores Google cookies/passwords.
    def build(self):
        self.title="Play Points Weekly"
        self.path=os.path.join(self.user_data_dir,"accounts.json")
        self.accounts=self.load()
        root=BoxLayout(orientation="vertical",padding=dp(12),spacing=dp(9))
        root.add_widget(Label(text="Play Points Weekly",font_size="22sp",bold=True,
            size_hint_y=None,height=dp(44),color=(0.38,0.65,1,1)))
        bar=BoxLayout(size_hint_y=None,height=dp(46),spacing=dp(8))
        add=Button(text="+ Add account",background_normal="",background_color=(0.12,0.48,0.85,1))
        add.bind(on_release=self.add_popup)
        openb=Button(text="Open official rewards",background_normal="",background_color=(0.12,0.62,0.38,1))
        openb.bind(on_release=self.open_rewards)
        bar.add_widget(add); bar.add_widget(openb); root.add_widget(bar)
        scroll=ScrollView()
        self.rows=BoxLayout(orientation="vertical",size_hint_y=None,spacing=dp(7))
        self.rows.bind(minimum_height=self.rows.setter("height"))
        scroll.add_widget(self.rows); root.add_widget(scroll)
        self.status=Label(text="Add an account nickname. Track reward status manually.",
            size_hint_y=None,height=dp(66),color=(0.88,0.91,0.96,1),halign="center",valign="middle")
        self.status.bind(size=self.status.setter("text_size")); root.add_widget(self.status)
        self.refresh(); return root

    def load(self):
        try:
            with open(self.path,encoding="utf-8") as f:
                d=json.load(f)
            return d if isinstance(d,dict) else {}
        except (OSError,ValueError,TypeError): return {}

    def save(self):
        os.makedirs(os.path.dirname(self.path),exist_ok=True)
        tmp=self.path+".tmp"
        with open(tmp,"w",encoding="utf-8") as f: json.dump(self.accounts,f,ensure_ascii=False,indent=2)
        os.replace(tmp,self.path)

    def refresh(self):
        self.rows.clear_widgets()
        if not self.accounts:
            self.rows.add_widget(Label(text="No accounts yet.",size_hint_y=None,height=dp(55),color=(.65,.7,.8,1)))
            return
        for alias,rec in list(self.accounts.items()):
            row=BoxLayout(size_hint_y=None,height=dp(58),spacing=dp(5))
            claimed=bool(rec.get("claimed",False))
            label=Label(text=f"{alias}\n{'Claimed this week' if claimed else 'Not marked yet'}",
                size_hint_x=.48,color=(1,1,1,1),halign="left",valign="middle")
            label.bind(size=label.setter("text_size"))
            mark=Button(text="Undo" if claimed else "Mark claimed",size_hint_x=.32,font_size="12sp",
                background_normal="",background_color=(.35,.42,.55,1) if claimed else (.12,.62,.38,1))
            mark.bind(on_release=lambda _b,a=alias:self.toggle(a))
            delete=Button(text="Delete",size_hint_x=.20,font_size="12sp",background_normal="",background_color=(.75,.2,.2,1))
            delete.bind(on_release=lambda _b,a=alias:self.remove(a))
            row.add_widget(label); row.add_widget(mark); row.add_widget(delete); self.rows.add_widget(row)

    def add_popup(self,*_):
        content=BoxLayout(orientation="vertical",padding=dp(12),spacing=dp(9))
        field=TextInput(hint_text="Account nickname (e.g. Main)",multiline=False,size_hint_y=None,height=dp(46))
        buttons=BoxLayout(size_hint_y=None,height=dp(44),spacing=dp(8))
        save=Button(text="Save",background_normal="",background_color=(.12,.62,.38,1))
        cancel=Button(text="Cancel",background_normal="",background_color=(.4,.4,.45,1))
        buttons.add_widget(save); buttons.add_widget(cancel); content.add_widget(field); content.add_widget(buttons)
        popup=Popup(title="Add account nickname",content=content,size_hint=(.9,.34),auto_dismiss=False)
        def commit(_):
            alias=field.text.strip()
            if not alias: self.status.text="Enter a nickname."; return
            if alias in self.accounts: self.status.text="Nickname already exists."; return
            self.accounts[alias]={"claimed":False,"updated":""}
            self.save(); self.refresh(); self.status.text=f"Added {alias}."; popup.dismiss()
        save.bind(on_release=commit); cancel.bind(on_release=popup.dismiss); popup.open()

    def toggle(self,alias):
        rec=self.accounts.get(alias)
        if rec is None: return
        rec["claimed"]=not bool(rec.get("claimed",False))
        rec["updated"]=datetime.now().isoformat(timespec="minutes")
        self.save(); self.refresh(); self.status.text=f"{alias}: status updated manually."

    def remove(self,alias):
        self.accounts.pop(alias,None); self.save(); self.refresh(); self.status.text=f"Removed {alias}."

    def open_rewards(self,*_):
        try:
            webbrowser.open(REWARDS_URL)
            self.status.text="Opened the official Google Play Points page."
        except Exception:
            self.status.text="Open Google Play Points in your browser."

if __name__=="__main__": WeeklyPointsApp().run()

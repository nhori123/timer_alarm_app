import tkinter as tk
from tkinter import ttk, TclError
from functools import partial

# 外部モジュールをインポート
from timer import Timer
from alarm import Alarm
import notifier
import storage

# --- 定数 ---
# アプリケーション全体で使う定数を定義し、可読性を向上させます。
NUM_TIMERS = 3
NUM_ALARMS = 3
UPDATE_INTERVAL_MS = 1000
# 遅延コールバック用の短い待機時間（Tkinter変数の更新を待つため）
DEFERRED_CALLBACK_MS = 50


class TimerTab(ttk.Frame):
    """タイマータブのUIとロジックを管理するクラス。"""
    def __init__(self, master, settings: dict, save_callback: callable):
        super().__init__(master)
        self.settings = settings
        self.save_settings = save_callback

        self.timers = [None] * NUM_TIMERS
        self.timer_widgets = []

        self._create_widgets()

    def _create_widgets(self):
        """タイマータブのウィジェットを作成・配置します。"""
        for i, timer_setting in enumerate(self.settings.get("timers", [])[:NUM_TIMERS]):
            frame = ttk.LabelFrame(self, text=f"タイマー {i+1}", padding=(10, 5))
            frame.pack(fill=tk.X, padx=10, pady=5, expand=True)

            name_label = ttk.Label(frame, text="名前:")
            name_entry = ttk.Entry(frame)
            name_entry.insert(0, timer_setting.get("name", f"タイマー {i+1}"))
            name_entry.bind("<FocusOut>", partial(self._on_settings_change, i))

            time_label = ttk.Label(frame, text="時間 (分):")
            command_callback = partial(self._on_settings_change, i)
            time_spinbox = ttk.Spinbox(frame, from_=1, to=180, width=5, command=command_callback)
            duration = timer_setting.get("duration_minutes", 25)
            time_spinbox.set(duration)

            remaining_time_label = ttk.Label(frame, text=Timer.format_time(duration * 60), font=("Helvetica", 24, "bold"), anchor=tk.W)

            button_frame = ttk.Frame(frame)
            start_button = ttk.Button(button_frame, text="開始", command=partial(self._start_timer, i))
            stop_button = ttk.Button(button_frame, text="停止", command=partial(self._stop_timer, i), state=tk.DISABLED)
            reset_button = ttk.Button(button_frame, text="リセット", command=partial(self._reset_timer, i))

            frame.columnconfigure(1, weight=1)
            name_label.grid(row=0, column=0, padx=(0, 5), pady=5, sticky=tk.W)
            name_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
            time_label.grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
            time_spinbox.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
            remaining_time_label.grid(row=1, column=0, columnspan=2, padx=0, pady=10, sticky=tk.EW)
            button_frame.grid(row=1, column=2, columnspan=2, sticky=tk.E)
            start_button.pack(side=tk.LEFT, padx=2)
            stop_button.pack(side=tk.LEFT, padx=2)
            reset_button.pack(side=tk.LEFT, padx=2)

            self.timer_widgets.append({
                "name": name_entry, "spinbox": time_spinbox, "label": remaining_time_label,
                "start_btn": start_button, "stop_btn": stop_button
            })

    def _on_settings_change(self, index: int, event=None):
        """タイマー設定（名前、時間）が変更されたときに呼び出されます。"""
        widgets = self.timer_widgets[index]
        if self.timers[index] is None:
            try:
                duration_min = float(widgets["spinbox"].get())
                widgets["label"].config(text=Timer.format_time(duration_min * 60))
            except (ValueError, TclError):
                widgets["label"].config(text="00:00")
        
        try:
            self.settings["timers"][index]["name"] = widgets["name"].get()
            self.settings["timers"][index]["duration_minutes"] = int(widgets["spinbox"].get())
            self.save_settings()
        except (ValueError, TclError, IndexError):
            print(f"警告: タイマー{index+1}の設定保存中にエラーが発生しました。")

    def _start_timer(self, index: int):
        widgets = self.timer_widgets[index]
        if self.timers[index] is None:
            try:
                duration_min = float(widgets["spinbox"].get())
                if duration_min <= 0: return
                on_finish_callback = partial(self._on_timer_finish, index)
                self.timers[index] = Timer(duration_minutes=duration_min, on_finish=on_finish_callback)
            except (ValueError, TclError): return
        
        self.timers[index].start()
        widgets["start_btn"].config(state=tk.DISABLED)
        widgets["stop_btn"].config(state=tk.NORMAL)
        widgets["spinbox"].config(state=tk.DISABLED)

    def _stop_timer(self, index: int):
        if self.timers[index] and self.timers[index].is_running:
            self.timers[index].stop()
            widgets = self.timer_widgets[index]
            widgets["start_btn"].config(state=tk.NORMAL)
            widgets["stop_btn"].config(state=tk.DISABLED)

    def _reset_timer(self, index: int):
        self._stop_timer(index)
        self.timers[index] = None
        widgets = self.timer_widgets[index]
        widgets["spinbox"].config(state=tk.NORMAL)
        self._on_settings_change(index)

    def _on_timer_finish(self, index: int):
        widgets = self.timer_widgets[index]
        timer_name = widgets["name"].get()
        notifier.send_notification(title=f"タイマー完了: {timer_name}", message="時間です！")
        notifier.play_sound()
        self._reset_timer(index)

    def update_state(self):
        """タイマーの状態を定期的にチェックし、UIに反映します。"""
        for i, timer in enumerate(self.timers):
            if timer and timer.is_running:
                timer.check_and_finish()
                remaining_seconds = timer.get_remaining_seconds()
                self.timer_widgets[i]["label"].config(text=Timer.format_time(remaining_seconds))


class AlarmTab(ttk.Frame):
    """アラームタブのUIとロジックを管理するクラス。"""
    def __init__(self, master, settings: dict, save_callback: callable):
        super().__init__(master)
        self.settings = settings
        self.save_settings = save_callback

        self.alarms = []
        self.alarm_widgets = []

        self._create_widgets()
        self._initialize_alarms()

    def _create_widgets(self):
        weekdays_jp = ["月", "火", "水", "木", "金", "土", "日"]
        for i in range(NUM_ALARMS):
            frame = ttk.LabelFrame(self, text=f"アラーム {i+1}", padding=(10, 5))
            frame.pack(fill=tk.X, padx=10, pady=5, expand=True)

            name_entry = ttk.Entry(frame)
            name_entry.bind("<FocusOut>", partial(self._on_settings_change, i))

            time_entry = ttk.Entry(frame, width=8)
            time_entry.bind("<FocusOut>", partial(self._on_settings_change, i))

            command_callback = partial(self._on_settings_change, i)
            enabled_var = tk.BooleanVar()
            enabled_switch = ttk.Checkbutton(frame, text="有効", variable=enabled_var, style="Switch.TCheckbutton", command=command_callback)
            
            repeat_var = tk.BooleanVar()
            repeat_switch = ttk.Checkbutton(frame, text="繰り返し", variable=repeat_var, command=command_callback)

            weekday_frame = ttk.Frame(frame)
            weekday_vars = [tk.BooleanVar() for _ in range(7)]
            for day_text, day_var in zip(weekdays_jp, weekday_vars):
                cb = ttk.Checkbutton(weekday_frame, text=day_text, variable=day_var, command=command_callback)
                cb.pack(side=tk.LEFT, padx=2)

            status_label = ttk.Label(frame, text="状態", anchor=tk.W)

            frame.columnconfigure(1, weight=1)
            ttk.Label(frame, text="名前:").grid(row=0, column=0, padx=(0, 5), pady=2, sticky=tk.W)
            name_entry.grid(row=0, column=1, columnspan=3, padx=5, pady=2, sticky=tk.EW)
            enabled_switch.grid(row=0, column=4, padx=5, pady=2, sticky=tk.E)
            ttk.Label(frame, text="時刻 (HH:MM):").grid(row=1, column=0, padx=(0, 5), pady=2, sticky=tk.W)
            time_entry.grid(row=1, column=1, padx=5, pady=2, sticky=tk.W)
            repeat_switch.grid(row=1, column=2, padx=10, pady=2, sticky=tk.W)
            weekday_frame.grid(row=2, column=0, columnspan=5, pady=5, sticky=tk.W)
            status_label.grid(row=3, column=0, columnspan=5, pady=5, sticky=tk.W)

            self.alarm_widgets.append({
                "name": name_entry, "time": time_entry, "enabled_var": enabled_var,
                "status_label": status_label, "repeat_var": repeat_var,
                "weekday_frame": weekday_frame, "weekday_vars": weekday_vars
            })

    def _initialize_alarms(self):
        for i, alarm_setting in enumerate(self.settings.get("alarms", [])[:NUM_ALARMS]):
            on_trigger_callback = partial(self._on_alarm_trigger, i)
            alarm = Alarm(on_trigger=on_trigger_callback, **alarm_setting)
            self.alarms.append(alarm)
            self._update_ui_from_object(i)

    def _on_settings_change(self, index: int, event=None):
        self.after(DEFERRED_CALLBACK_MS, partial(self._on_settings_change_deferred, index))

    def _on_settings_change_deferred(self, index: int):
        if not self.alarms or len(self.alarms) <= index: return
        widgets = self.alarm_widgets[index]
        alarm = self.alarms[index]

        alarm.name = widgets["name"].get()
        alarm.time_str = widgets["time"].get()
        alarm.repeat = widgets["repeat_var"].get()
        alarm.weekdays = [i for i, var in enumerate(widgets["weekday_vars"]) if var.get()]
        alarm.set_enabled(widgets["enabled_var"].get())

        self.settings["alarms"][index] = {
            "name": alarm.name, "time_str": alarm.time_str, "weekdays": alarm.weekdays,
            "repeat": alarm.repeat, "enabled": alarm.enabled
        }
        self.save_settings()
        self._update_ui_from_object(index)

    def _toggle_weekday_frame(self, index: int):
        widgets = self.alarm_widgets[index]
        if widgets["repeat_var"].get():
            widgets["weekday_frame"].grid()
        else:
            widgets["weekday_frame"].grid_remove()

    def _on_alarm_trigger(self, index: int):
        alarm = self.alarms[index]
        notifier.send_notification(title=f"アラーム: {alarm.name}", message="時間です！")
        notifier.play_sound()
        self._update_ui_from_object(index)
        self.save_settings()

    def _update_ui_from_object(self, index: int):
        alarm = self.alarms[index]
        widgets = self.alarm_widgets[index]

        widgets["name"].delete(0, tk.END); widgets["name"].insert(0, alarm.name)
        widgets["time"].delete(0, tk.END); widgets["time"].insert(0, alarm.time_str)
        widgets["enabled_var"].set(alarm.enabled)
        widgets["repeat_var"].set(alarm.repeat)
        for i, var in enumerate(widgets["weekday_vars"]):
            var.set(i in alarm.weekdays)
        
        widgets["status_label"].config(text=alarm.get_status_text())
        self._toggle_weekday_frame(index)

    def update_state(self):
        """アラームの状態を定期的にチェックし、UIに反映します。"""
        for alarm in self.alarms:
            if alarm.enabled:
                alarm.check_and_trigger()


class App(tk.Frame):
    """アプリケーションのメインUIを構築し、全体を管理するクラス。"""
    def __init__(self, master: tk.Tk):
        super().__init__(master)
        self.pack(fill=tk.BOTH, expand=True)

        self.settings = storage.load_settings()
        self.timer_tab = None
        self.alarm_tab = None

        self._create_widgets()
        self._update_app_state()
        self.master.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _create_widgets(self):
        notebook = ttk.Notebook(self)
        notebook.pack(pady=10, padx=10, fill='both', expand=True)

        self.timer_tab = TimerTab(notebook, self.settings, self.save_current_settings)
        notebook.add(self.timer_tab, text='タイマー')

        self.alarm_tab = AlarmTab(notebook, self.settings, self.save_current_settings)
        notebook.add(self.alarm_tab, text='アラーム')

    def save_current_settings(self):
        """現在の設定をファイルに保存します。"""
        storage.save_settings(self.settings)

    def _update_app_state(self):
        """定期的にタイマーとアラームの状態をチェックし、UIを更新します。"""
        if self.timer_tab:
            self.timer_tab.update_state()
        if self.alarm_tab:
            self.alarm_tab.update_state()
        
        self.master.after(UPDATE_INTERVAL_MS, self._update_app_state)

    def _on_closing(self):
        """ウィンドウが閉じられるときに呼び出されます。"""
        self.save_current_settings()
        self.master.destroy()


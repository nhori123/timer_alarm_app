import datetime
from typing import Callable, Optional, List
import utils

class Alarm:
    """
    アラームのロジック（状態、時刻、繰り返し）を管理するクラス。
    """
    def __init__(self, name: str, time_str: str, weekdays: List[int], repeat: bool, enabled: bool, on_trigger: Optional[Callable[[], None]] = None):
        """
        アラームを初期化します。
        :param name: アラーム名
        :param time_str: アラーム時刻 ("HH:MM")
        :param weekdays: 有効な曜日のリスト (月曜=0, 日曜=6)
        :param repeat: 繰り返しが有効か
        :param enabled: アラームが有効か
        :param on_trigger: アラーム発動時に呼び出されるコールバック関数
        """
        self.name = name
        self.time_str = time_str
        self.weekdays = weekdays
        self.repeat = repeat
        self.enabled = enabled
        self.on_trigger = on_trigger
        self.next_run_time: Optional[datetime.datetime] = None
        self.update_next_run_time()

    def update_next_run_time(self):
        """現在の設定に基づいて、次のアラーム日時を計算・更新します。"""
        if self.enabled:
            self.next_run_time = utils.calculate_next_alarm_datetime(self.time_str, self.weekdays)
        else:
            self.next_run_time = None

    def check_and_trigger(self):
        """
        アラーム時刻になったかを確認し、時刻が来ていればコールバックを呼び出します。
        UIループから定期的に呼び出されることを想定しています。
        """
        if not self.enabled or not self.next_run_time:
            return

        if datetime.datetime.now() >= self.next_run_time:
            print(f"アラーム '{self.name}' がトリガーされました。")
            if self.on_trigger:
                self.on_trigger()

            if not self.repeat:
                self.enabled = False
            
            # 次回のアラーム時刻を再計算
            self.update_next_run_time()

    def set_enabled(self, enabled: bool):
        """アラームの有効/無効を切り替え、次回実行時刻を更新します。"""
        self.enabled = enabled
        self.update_next_run_time()

    def get_status_text(self) -> str:
        """UI表示用のステータス文字列を返します。"""
        if not self.enabled:
            return "停止中"
        if self.next_run_time:
            return f"次回: {self.next_run_time.strftime('%a %H:%M')}" # 例: Mon 08:30
        return "予定なし"
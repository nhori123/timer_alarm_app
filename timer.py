import time
from typing import Callable, Optional

class Timer:
    """
    タイマーのロジック（状態と時間）を管理するクラス。
    UIのループとは独立して動作するように設計されています。
    """
    def __init__(self, duration_minutes: float, on_finish: Optional[Callable[[], None]] = None):
        """
        タイマーを初期化します。
        :param duration_minutes: タイマーの時間（分単位）
        :param on_finish: タイマー完了時に呼び出されるコールバック関数
        """
        self._initial_duration_seconds = duration_minutes * 60
        self.on_finish = on_finish
        
        self._end_time = 0.0
        self._paused_remaining_seconds = self._initial_duration_seconds
        self.is_running = False

    def start(self):
        """タイマーを開始または再開します。"""
        if not self.is_running:
            self._end_time = time.time() + self._paused_remaining_seconds
            self.is_running = True

    def stop(self):
        """タイマーを一時停止します。"""
        if self.is_running:
            self._paused_remaining_seconds = self.get_remaining_seconds()
            self.is_running = False

    def reset(self):
        """タイマーを初期状態にリセットします。"""
        self.is_running = False
        self._paused_remaining_seconds = self._initial_duration_seconds

    def get_remaining_seconds(self) -> float:
        """残り時間を秒単位で返します。"""
        if not self.is_running:
            return self._paused_remaining_seconds
        
        remaining = self._end_time - time.time()
        return max(0.0, remaining)

    def check_and_finish(self):
        """
        タイマーが完了したかチェックし、完了していればコールバックを呼び出します。
        UIループから定期的に呼び出されることを想定しています。
        """
        if self.is_running and self.get_remaining_seconds() == 0:
            self.is_running = False
            if self.on_finish:
                self.on_finish()

    @staticmethod
    def format_time(seconds: float) -> str:
        """秒を MM:SS 形式の文字列に変換します。"""
        seconds = int(seconds)
        mins, secs = divmod(seconds, 60)
        return f"{mins:02d}:{secs:02d}"
    
import datetime
from typing import List, Optional

def calculate_next_alarm_datetime(alarm_time_str: str, enabled_weekdays: List[int]) -> Optional[datetime.datetime]:
    """
    指定されたアラーム時刻と曜日設定に基づいて、次のアラーム日時を計算します。

    :param alarm_time_str: アラーム時刻 ("HH:MM"形式の文字列)
    :param enabled_weekdays: 有効な曜日のリスト (月曜日=0, 日曜日=6)
    :return: 次のアラーム日時(datetimeオブジェクト)。計算できない場合はNone。
    """
    if not enabled_weekdays:
        return None

    try:
        alarm_hour, alarm_minute = map(int, alarm_time_str.split(':'))
        alarm_time = datetime.time(hour=alarm_hour, minute=alarm_minute)
    except (ValueError, TypeError):
        print(f"エラー: 時刻フォーマットが不正です: {alarm_time_str}")
        return None

    now = datetime.datetime.now()

    # 今日から7日先までをチェック
    for i in range(8):
        target_day = now + datetime.timedelta(days=i)

        if target_day.weekday() in enabled_weekdays:
            # 有効な曜日が見つかったので、その日のアラーム日時を作成
            next_alarm_dt = target_day.replace(hour=alarm_time.hour, minute=alarm_time.minute, second=0, microsecond=0)

            # 計算した日時が現在より未来であれば、それが次のアラーム時刻
            if next_alarm_dt > now:
                return next_alarm_dt

    return None # 該当する未来のアラームが見つからなかった場合

if __name__ == '__main__':
    # このファイルが直接実行されたときにテストコードを動かす
    print("--- ユーティリティ機能のテストを開始します ---")
    
    # テストケース1: 月曜日(0)と水曜日(2)の10:30に設定
    # 今日が月曜日の9:00なら、今日の10:30が返る
    # 今日が月曜日の11:00なら、水曜日の10:30が返る
    next_alarm = calculate_next_alarm_datetime("10:30", [0, 2]) 
    print(f"次のアラーム予定 (月・水 10:30): {next_alarm}")

    # テストケース2: 毎日19:00に設定
    next_alarm_daily = calculate_next_alarm_datetime("19:00", list(range(7)))
    print(f"次のアラーム予定 (毎日 19:00): {next_alarm_daily}")
    print("--- テストを終了します ---")
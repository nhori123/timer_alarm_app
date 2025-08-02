import json
import os
from typing import Dict, Any

# このファイルの絶対パスからプロジェクトのルートディレクトリを特定
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(PROJECT_ROOT, 'config')
SETTINGS_FILE = os.path.join(CONFIG_DIR, 'settings.json')

def get_default_settings() -> Dict[str, Any]:
    """
    アプリケーションのデフォルト設定を返します。
    """
    return {
        "timers": [
            {"name": "ポモドーロ", "duration_minutes": 25},
            {"name": "短い休憩", "duration_minutes": 5},
            {"name": "長い休憩", "duration_minutes": 15}
        ],
        "alarms": [
            {"name": "朝の支度", "time_str": "07:00", "weekdays": [0, 1, 2, 3, 4], "repeat": True, "enabled": True},
            {"name": "ゴミ出し", "time_str": "08:30", "weekdays": [1], "repeat": True, "enabled": False},
            {"name": "会議リマインダー", "time_str": "15:00", "weekdays": [], "repeat": False, "enabled": False}
        ]
    }

def save_settings(data: Dict[str, Any]):
    """
    設定データをJSONファイルに保存します。
    :param data: 保存する設定データ（辞書型）
    """
    try:
        # configディレクトリが存在しない場合は作成
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"設定を保存しました: {SETTINGS_FILE}")
    except IOError as e:
        print(f"エラー: 設定ファイルの保存に失敗しました。: {e}")

def load_settings() -> Dict[str, Any]:
    """
    JSONファイルから設定データを読み込みます。
    ファイルが存在しない場合や読み込みに失敗した場合は、デフォルト設定を返します。
    """
    defaults = get_default_settings()
    if not os.path.exists(SETTINGS_FILE):
        print("設定ファイルが見つかりません。デフォルト設定を返します。")
        return defaults
    
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            print(f"設定を読み込みました: {SETTINGS_FILE}")

            # 読み込んだデータに不足しているキーがあれば、デフォルト値で補完する
            if "timers" not in data:
                data["timers"] = defaults["timers"]
            # alarmsキーがない、またはリストが空の場合にデフォルト値で補完
            if "alarms" not in data or not data["alarms"]:
                data["alarms"] = defaults["alarms"]

            return data
    except (IOError, json.JSONDecodeError) as e:
        print(f"エラー: 設定ファイルの読み込みに失敗しました。: {e}")
        print("デフォルト設定を返します。")
        return defaults

if __name__ == '__main__':
    # このファイルが直接実行されたときにテストコードを動かす
    print("--- 設定保存・読込機能のテストを開始します ---")
    test_settings = get_default_settings()
    save_settings(test_settings)
    loaded = load_settings()
    assert test_settings == loaded
    print("--- テストを正常に終了しました ---")
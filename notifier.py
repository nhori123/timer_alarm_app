import subprocess
import os

# このファイルの絶対パスからプロジェクトのルートディレクトリを特定
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SOUND_PATH = os.path.join(PROJECT_ROOT, 'assets', 'sounds', 'default.oga')

def send_notification(title: str, message: str):
    """
    デスクトップ通知を送信します。
    :param title: 通知のタイトル
    :param message: 通知の本文
    """
    try:
        # `check=True` をつけると、コマンドがエラーコードを返した場合に例外が発生する
        subprocess.run(['notify-send', title, message], check=True)
        print(f"通知を送信しました: '{title}: {message}'")
    except FileNotFoundError:
        print("エラー: 'notify-send' コマンドが見つかりません。")
        print("解決策: 'sudo apt-get install libnotify-bin' を実行してください。")
    except subprocess.CalledProcessError as e:
        print(f"エラー: 通知の送信に失敗しました。: {e}")

def play_sound(sound_path: str = DEFAULT_SOUND_PATH):
    """
    音声ファイルを再生します。
    :param sound_path: 再生する音声ファイルのパス。指定がなければデフォルトの音声を再生します。
    """
    if not os.path.exists(sound_path):
        print(f"エラー: 音声ファイルが見つかりません: {sound_path}")
        print("解決策: 'assets/sounds/' ディレクトリに音声ファイルを配置してください。")
        return

    try:
        subprocess.run(['paplay', sound_path], check=True)
        print(f"音声を再生しました: {sound_path}")
    except FileNotFoundError:
        print("エラー: 'paplay' コマンドが見つかりません。")
        print("解決策: 'sudo apt-get install pulseaudio-utils' を実行してください。")
    except subprocess.CalledProcessError as e:
        print(f"エラー: 音声の再生に失敗しました。: {e}")

if __name__ == '__main__':
    # このファイルが直接実行されたときにテストコードを動かす
    print("--- 通知機能のテストを開始します ---")
    send_notification("タイマー＆アラーム", "これはテスト通知です。")
    play_sound()
    print("\n--- テストを終了します ---")

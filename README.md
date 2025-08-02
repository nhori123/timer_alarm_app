# タイマー & アラーム アプリケーション

Xubuntuデスクトップ環境向けのシンプルなタイマー＆アラームアプリケーションです。Pythonと標準GUIライブラリであるTkinterで構築されており、軽量な動作を目指しています。

## 主な機能

- タブによる分かりやすいUI（タイマー / アラーム）
- 最大3つまで設定可能なタイマー機能
- 最大3つまで設定可能なアラーム機能
  - 繰り返し設定（一回のみ / 毎日 / 曜日指定）
- デスクトップ通知機能 (`notify-send`)
- 音声によるアラート機能 (`paplay`)
- 設定の自動保存・復元機能（JSON形式）

## 動作環境 / 必要なパッケージ

- **OS**: Xubuntu (または他のDebian/UbuntuベースのLinuxディストリビューション)
- **Python**: 3.x
- **Tkinter**: `python3-tk`
- **通知**: `libnotify-bin`
- **音声**: `pulseaudio-utils`

## インストール

1. このリポジトリをクローンするか、プロジェクトファイルをダウンロードします。

2. 必要なパッケージをインストールします。ターミナルで以下のコマンドを実行してください。
   ```bash
   sudo apt-get update
   sudo apt-get install python3-tk libnotify-bin pulseaudio-utils
   ```

## 実行方法

プロジェクトのルートディレクトリで、以下のコマンドを実行します。

```bash
python3 main.py
```

アプリケーションウィンドウが表示され、タイマーとアラーム機能が利用できます。
設定は `config/settings.json` に自動で保存されます。

## カスタマイズ

### 音声ファイルの変更

タイマーやアラームが鳴ったときの音を変更するには、以下の手順に従ってください。

1.  お好みの音声ファイル（`.oga`, `.wav`など `paplay` で再生可能な形式）を用意します。
2.  そのファイル名を `default.oga` に変更します。
3.  プロジェクト内の `assets/sounds/` ディレクトリにある既存の `default.oga` ファイルを、新しいファイルで上書きします。

次回から、アプリケーションは変更された音声を再生します。

#### 補足
`notifier.py`内で、再生する音声ファイルは`DEFAULT_SOUND_PATH`という変数で定義されており、これは`assets/sounds/default.oga`を指しています。

## ファイル構成

```
timer_alarm_app/
├── main.py              # アプリケーションのエントリーポイント
├── ui.py                # GUIコンポーネントとレイアウト
├── timer.py             # タイマー機能のロジック
├── alarm.py             # アラーム機能のロジック
├── notifier.py          # デスクトップ通知と音声再生
├── storage.py           # 設定の保存・読み込み
├── utils.py             # 共通の補助関数
├── assets/
│   └── sounds/
│           └── default.oga  # デフォルトの音声ファイル
├── config/
│   └── settings.json    # ユーザー設定ファイル
└── README.md            # このファイル
```

---

This application was developed with the assistance of an AI coding assistant.

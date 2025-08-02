import tkinter as tk
from ui import App

def main():
    """
    アプリケーションのメインエントリーポイント。
    Tkinterのルートウィンドウを初期化し、メインループを開始します。
    """
    root = tk.Tk()
    root.title("タイマー & アラーム")
    root.geometry("900x750")  # ウィンドウサイズを前回計算した値に修正

    app = App(master=root)
    root.mainloop()

if __name__ == "__main__":
    main()

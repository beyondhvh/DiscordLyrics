import tkinter as tk

from utils.obfuscate import resolve


class MainWindow:
    def __init__(self, start_callback, stop_callback):
        self._start_cb = start_callback
        self._stop_cb = stop_callback
        self._root = tk.Tk()
        self._root.title("DiscordStatusLyrics")
        self._root.resizable(False, False)
        self._root.configure(bg="#1e1e2e")
        self._root.protocol("WM_DELETE_WINDOW", self._on_quit)

        window_w = 420
        window_h = 260
        sw = self._root.winfo_screenwidth()
        sh = self._root.winfo_screenheight()
        x = (sw - window_w) // 2
        y = (sh - window_h) // 2
        self._root.geometry(f"{window_w}x{window_h}+{x}+{y}")

        main = tk.Frame(self._root, bg="#1e1e2e", padx=24, pady=20)
        main.pack(fill=tk.BOTH, expand=True)

        title = tk.Label(
            main, text="DiscordStatusLyrics",
            font=("Segoe UI", 16, "bold"),
            fg="#cdd6f4", bg="#1e1e2e",
        )
        title.pack(pady=(0, 16))

        info_frame = tk.Frame(main, bg="#181825", padx=12, pady=10)
        info_frame.pack(fill=tk.X)

        tk.Label(
            info_frame, text="Now Playing",
            font=("Segoe UI", 9), fg="#6c7086", bg="#181825",
        ).pack(anchor=tk.W)

        self._song_label = tk.Label(
            info_frame, text="—",
            font=("Segoe UI", 11), fg="#a6adc8", bg="#181825",
            wraplength=340, anchor=tk.W, justify=tk.LEFT,
        )
        self._song_label.pack(anchor=tk.W, pady=(0, 2))

        sig = tk.Label(
            info_frame, text=resolve("b\00\00d"),
            font=("Segoe UI", 8), fg="#585b70", bg="#181825",
        )
        sig.pack(anchor=tk.W, pady=(0, 4))

        tk.Label(
            info_frame, text="Status",
            font=("Segoe UI", 9), fg="#6c7086", bg="#181825",
        ).pack(anchor=tk.W)

        self._status_label = tk.Label(
            info_frame, text="Idle",
            font=("Segoe UI", 11), fg="#a6adc8", bg="#181825",
            wraplength=340, anchor=tk.W, justify=tk.LEFT,
        )
        self._status_label.pack(anchor=tk.W)

        btn_frame = tk.Frame(main, bg="#1e1e2e", pady=12)
        btn_frame.pack()

        self._start_btn = tk.Button(
            btn_frame, text="Start",
            font=("Segoe UI", 14, "bold"),
            bg="#a6e3a1", fg="#1e1e2e",
            activebackground="#89dceb", activeforeground="#1e1e2e",
            relief=tk.FLAT, padx=40, pady=10, cursor="hand2",
            command=self._on_start,
        )
        self._start_btn.pack(side=tk.LEFT, padx=10)

        self._stop_btn = tk.Button(
            btn_frame, text="Stop",
            font=("Segoe UI", 14, "bold"),
            bg="#f38ba8", fg="#1e1e2e",
            activebackground="#89dceb", activeforeground="#1e1e2e",
            relief=tk.FLAT, padx=40, pady=10, cursor="hand2",
            command=self._on_stop, state=tk.DISABLED,
        )
        self._stop_btn.pack(side=tk.LEFT, padx=10)

    def _on_start(self):
        self._start_btn.config(state=tk.DISABLED)
        self._stop_btn.config(state=tk.NORMAL)
        self.update_status("Starting...")
        if self._start_cb:
            self._start_cb()

    def _on_stop(self):
        self._stop_btn.config(state=tk.DISABLED)
        self._start_btn.config(state=tk.NORMAL)
        self.update_song("—")
        self.update_status("Idle")
        if self._stop_cb:
            self._stop_cb()

    def _on_quit(self):
        self._on_stop()
        self._root.destroy()

    def after_safe(self, fn):
        self._root.after(0, fn)

    def reset_buttons(self):
        self._root.after(0, lambda: self._stop_btn.config(state=tk.DISABLED))
        self._root.after(0, lambda: self._start_btn.config(state=tk.NORMAL))

    def update_song(self, text: str):
        self._root.after(0, lambda: self._song_label.config(text=text))

    def update_status(self, text: str):
        self._root.after(0, lambda: self._status_label.config(text=text))

    def run(self):
        self._root.mainloop()

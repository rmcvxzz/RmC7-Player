import os
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from .audio import Audio
from .config import ACCENT, MUTED, load_config, save_config
from .playlist import Playlist


def format_time(seconds: float) -> str:
    seconds = max(int(seconds), 0)
    return f"{seconds // 60}:{seconds % 60:02d}"


class RmC7Player(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("RmC7-Player")
        self.geometry("420x640")
        self.resizable(False, False)

        self.audio = Audio()
        self.playlist = Playlist()
        self.repeat = False
        self.buttons = []
        self.folder = None
        self.dragging = False

        self.track_label = ctk.CTkLabel(
            self, text="No track loaded", font=("Segoe UI", 16, "bold"), wraplength=360
        )
        self.track_label.pack(pady=(20, 10))

        self.search = ctk.CTkEntry(self, width=360, placeholder_text="Search")
        self.search.pack()
        self.search.bind("<KeyRelease>", lambda event: self.filter_list())

        self.playlist_frame = ctk.CTkScrollableFrame(self, width=360, height=260)
        self.playlist_frame.pack(pady=10, padx=20)

        self.seek_slider = ctk.CTkSlider(self, from_=0, to=1, width=360)
        self.seek_slider.set(0)
        self.seek_slider.pack()
        self.seek_slider.bind("<ButtonPress-1>", self.start_drag, add="+")
        self.seek_slider.bind("<ButtonRelease-1>", self.end_drag, add="+")

        self.time_label = ctk.CTkLabel(self, text="0:00 / 0:00")
        self.time_label.pack()

        controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        controls_frame.pack(pady=15)
        self.prev_btn = ctk.CTkButton(
            controls_frame, text="|<", width=50, command=self.prev_track
        )
        self.prev_btn.grid(row=0, column=0, padx=8)
        self.play_btn = ctk.CTkButton(
            controls_frame, text=">", width=65, command=self.toggle_play
        )
        self.play_btn.grid(row=0, column=1, padx=8)
        self.next_btn = ctk.CTkButton(
            controls_frame, text=">|", width=50, command=self.next_track
        )
        self.next_btn.grid(row=0, column=2, padx=8)
        self.shuffle_btn = ctk.CTkButton(
            controls_frame, text="SHUF", width=55, fg_color=MUTED, command=self.toggle_shuffle
        )
        self.shuffle_btn.grid(row=0, column=3, padx=4)
        self.repeat_btn = ctk.CTkButton(
            controls_frame, text="REP", width=45, fg_color=MUTED, command=self.toggle_repeat
        )
        self.repeat_btn.grid(row=0, column=4, padx=4)

        vol_frame = ctk.CTkFrame(self, fg_color="transparent")
        vol_frame.pack(pady=5)
        ctk.CTkLabel(vol_frame, text="VOL").pack(side="left", padx=5)
        self.vol_slider = ctk.CTkSlider(
            vol_frame, from_=0, to=1, width=200, command=self.set_volume
        )
        self.vol_slider.set(0.7)
        self.vol_slider.pack(side="left")

        self.load_btn = ctk.CTkButton(
            self,
            text="Load Music Folder",
            fg_color=MUTED,
            hover_color="#3a3a3a",
            command=self.load_folder,
        )
        self.load_btn.pack(pady=(15, 10))

        self.bind_key("<space>", self.toggle_play)
        self.bind_key("<Left>", lambda: self.skip(-5))
        self.bind_key("<Right>", lambda: self.skip(5))
        self.bind_key("<Control-Left>", self.prev_track)
        self.bind_key("<Control-Right>", self.next_track)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.restore()
        self.tick()

    def bind_key(self, key: str, action) -> None:
        def handler(event):
            if event.widget is not self.search._entry:
                action()

        self.bind(key, handler)

    def load_folder(self) -> None:
        folder = filedialog.askdirectory()
        if folder:
            self.open_folder(folder)
            if self.playlist.tracks:
                self.play_track(0)

    def open_folder(self, folder: str) -> bool:
        try:
            tracks = self.playlist.load(folder)
        except OSError:
            self.track_label.configure(text="Unable to load that folder")
            return False

        self.audio.stop()
        self.folder = folder
        self.play_btn.configure(text=">")
        self.track_label.configure(
            text=f"{len(tracks)} track{'s' if len(tracks) != 1 else ''} loaded"
        )
        for button in self.buttons:
            button.destroy()
        self.buttons = [
            ctk.CTkButton(
                self.playlist_frame,
                text=Path(path).name,
                anchor="w",
                fg_color="transparent",
                hover_color="#333333",
                command=lambda index=index: self.play_track(index),
            )
            for index, path in enumerate(tracks)
        ]
        self.filter_list()
        return True

    def filter_list(self) -> None:
        query = self.search.get().lower()
        for button in self.buttons:
            button.pack_forget()
            if query in button.cget("text").lower():
                button.pack(fill="x", pady=2)

    def play_track(self, index: int) -> None:
        if not self.playlist.tracks:
            return
        self.playlist.select(index)
        self.start_current()

    def start_current(self) -> None:
        for index, button in enumerate(self.buttons):
            button.configure(
                fg_color=ACCENT if index == self.playlist.current else "transparent"
            )
        path = self.playlist.tracks[self.playlist.current]
        name = os.path.basename(path)
        loaded = self.audio.play(path)
        self.play_btn.configure(text="||" if loaded else ">")
        self.track_label.configure(text=name if loaded else f"Can't play {name}")

    def toggle_play(self) -> None:
        if not self.playlist.tracks:
            return
        if not self.audio.playing:
            self.start_current()
            return
        self.audio.toggle_pause()
        self.play_btn.configure(text=">" if self.audio.paused else "||")

    def next_track(self) -> None:
        if self.playlist.tracks:
            self.play_track(self.playlist.next_index())

    def prev_track(self) -> None:
        if not self.playlist.tracks:
            return
        if self.audio.position() <= 3:
            self.playlist.back()
        self.start_current()

    def toggle_shuffle(self) -> None:
        self.playlist.shuffle = not self.playlist.shuffle
        self.shuffle_btn.configure(
            fg_color=ACCENT if self.playlist.shuffle else MUTED
        )

    def toggle_repeat(self) -> None:
        self.repeat = not self.repeat
        self.repeat_btn.configure(fg_color=ACCENT if self.repeat else MUTED)

    def skip(self, seconds: float) -> None:
        self.audio.seek(self.audio.position() + seconds)

    def start_drag(self, event) -> None:
        self.dragging = True

    def end_drag(self, event) -> None:
        self.dragging = False
        self.audio.seek(self.seek_slider.get() * self.audio.duration)

    def tick(self) -> None:
        if self.audio.finished():
            if self.repeat:
                self.start_current()
            else:
                self.next_track()

        duration = self.audio.duration
        position = self.audio.position()
        if self.dragging:
            position = self.seek_slider.get() * duration
        else:
            self.seek_slider.set(min(position / duration, 1) if duration else 0)
        self.time_label.configure(
            text=f"{format_time(position)} / {format_time(duration)}"
        )
        self.after(250, self.tick)

    def set_volume(self, value: float) -> None:
        self.audio.set_volume(value)

    def restore(self) -> None:
        settings = load_config()
        self.vol_slider.set(settings.volume)
        self.set_volume(settings.volume)
        if settings.folder and Path(settings.folder).is_dir():
            self.open_folder(settings.folder)

    def on_close(self) -> None:
        save_config(self.folder, self.vol_slider.get())
        self.destroy()


def main() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = RmC7Player()
    app.mainloop()

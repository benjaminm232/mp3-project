import tkinter as tk
from tkinter import filedialog, messagebox
import pygame
from pathlib import Path


folder = Path(__file__).parent

songs = [
    ("Song 1", folder / "song1.mp3"),
    ("Song 2", folder / "song2.mp3"),
    ("Song 3", folder / "song3.mp3")
]

saved_songs = folder / "added_songs.txt"
if saved_songs.exists():
    for saved_path in saved_songs.read_text(encoding="utf-8").splitlines():
        path = Path(saved_path)
        songs.append((path.stem, path))


class MusicPlayer:
    def __init__(self, window):
        self.window = window
        self.window.title("Music Player")
        self.current = 0

        pygame.mixer.init()

        self.label = tk.Label(window, text="Select a song")
        self.label.pack(pady=10)

        self.listbox = tk.Listbox(window, width=40, height=7)
        self.listbox.pack(padx=10)

        for name, path in songs:
            self.listbox.insert(tk.END, name)

        tk.Button(window, text="Play", command=self.play).pack(pady=5)
        tk.Button(window, text="Pause", command=self.pause).pack(pady=2)
        tk.Button(window, text="Stop", command=self.stop).pack(pady=2)
        tk.Button(window, text="Previous", command=self.previous).pack(pady=2)
        tk.Button(window, text="Next", command=self.next).pack(pady=2)
        tk.Button(window, text="Add Song", command=self.add_song).pack(pady=5)

        self.window.protocol("WM_DELETE_WINDOW", self.close)

    def play(self):
        selected = self.listbox.curselection()

        if selected:
            self.current = selected[0]

        name, path = songs[self.current]

        if not path.exists():
            messagebox.showerror("Error", "Song file not found")
            return

        pygame.mixer.music.load(str(path))
        pygame.mixer.music.play()
        self.label.config(text="Now playing: " + name)

    def pause(self):
        pygame.mixer.music.pause()

    def stop(self):
        pygame.mixer.music.stop()

    def previous(self):
        self.current = (self.current - 1) % len(songs)
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(self.current)
        self.play()

    def next(self):
        self.current = (self.current + 1) % len(songs)
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(self.current)
        self.play()

    def add_song(self):
        file = filedialog.askopenfilename(
            title="Choose a song",
            filetypes=[("MP3 files", "*.mp3")]
        )

        if file:
            path = Path(file)
            songs.append((path.stem, path))
            self.listbox.insert(tk.END, path.stem)
            with saved_songs.open("a", encoding="utf-8") as file_list:
                file_list.write(str(path) + "\n")

    def close(self):
        pygame.mixer.music.stop()
        pygame.mixer.quit()
        self.window.destroy()


window = tk.Tk()
player = MusicPlayer(window)
window.mainloop()




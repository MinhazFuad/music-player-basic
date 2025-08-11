import os
import customtkinter as ctk
from tkinter import filedialog
import pygame
from mutagen.mp3 import MP3

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern Music Player")
        self.root.geometry("960x540")
        self.root.minsize(640, 360)

        pygame.mixer.init()

        self.playlist = []
        self.current_index = 0
        self.is_paused = False
        self.track_length = 0

        # Configure root grid to expand
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=0)
        self.root.grid_rowconfigure(2, weight=0)
        self.root.grid_rowconfigure(3, weight=0)
        self.root.grid_columnconfigure(0, weight=1)

        # Now Playing Label
        self.now_playing = ctk.CTkLabel(root, text="Now Playing: None", font=("Arial", 20))
        self.now_playing.grid(row=0, column=0, sticky="nsew", pady=10, padx=20)

        # Seek Bar
        self.seek_var = ctk.DoubleVar()
        self.seek_bar = ctk.CTkSlider(root, from_=0, to=100, variable=self.seek_var, command=self.seek_music)
        self.seek_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=10)

        # Control Buttons
        control_frame = ctk.CTkFrame(root)
        control_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
        control_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)  # Even button spacing

        ctk.CTkButton(control_frame, text="Prev", command=self.prev_song).grid(row=0, column=0, padx=5, sticky="ew")
        ctk.CTkButton(control_frame, text="Play", command=self.play_song).grid(row=0, column=1, padx=5, sticky="ew")
        ctk.CTkButton(control_frame, text="Pause", command=self.pause_song).grid(row=0, column=2, padx=5, sticky="ew")
        ctk.CTkButton(control_frame, text="Next", command=self.next_song).grid(row=0, column=3, padx=5, sticky="ew")

        # Volume Slider Frame (fixed size, non-responsive)
        volume_frame = ctk.CTkFrame(root, width=150, height=40)
        volume_frame.grid(row=3, column=0, pady=10, padx=20)
        volume_frame.grid_propagate(False)  # Prevent frame resizing based on content

        self.volume_slider = ctk.CTkSlider(volume_frame, from_=0, to=1, number_of_steps=10, width=150, command=self.set_volume)
        self.volume_slider.set(0.5)
        self.volume_slider.pack(expand=True, fill="none")  # fixed size slider in fixed frame

        # Load Button
        self.load_btn = ctk.CTkButton(root, text="Load Songs", command=self.load_songs)
        self.load_btn.grid(row=4, column=0, pady=10, padx=20, sticky="ew")

        self.update_seek_bar()

    def load_songs(self):
        files = filedialog.askopenfilenames(filetypes=[("Audio Files", "*.mp3 *.wav")])
        if files:
            self.playlist = list(files)
            self.current_index = 0
            self.update_now_playing()

    def play_song(self):
        if not self.playlist:
            return
        song = self.playlist[self.current_index]
        pygame.mixer.music.load(song)
        pygame.mixer.music.play()
        self.is_paused = False
        self.track_length = MP3(song).info.length if song.lower().endswith(".mp3") else 0
        self.update_now_playing()

    def pause_song(self):
        if self.is_paused:
            pygame.mixer.music.unpause()
            self.is_paused = False
        else:
            pygame.mixer.music.pause()
            self.is_paused = True

    def next_song(self):
        if not self.playlist:
            return
        self.current_index = (self.current_index + 1) % len(self.playlist)
        self.play_song()

    def prev_song(self):
        if not self.playlist:
            return
        self.current_index = (self.current_index - 1) % len(self.playlist)
        self.play_song()

    def set_volume(self, val):
        pygame.mixer.music.set_volume(float(val))

    def seek_music(self, val):
        if self.track_length > 0:
            pos = float(val) * self.track_length / 100
            pygame.mixer.music.play(start=pos)

    def update_seek_bar(self):
        if pygame.mixer.music.get_busy() and not self.is_paused and self.track_length > 0:
            pos = pygame.mixer.music.get_pos() / 1000
            self.seek_var.set((pos / self.track_length) * 100)
            if pos >= self.track_length - 1:
                self.next_song()
        self.root.after(500, self.update_seek_bar)

    def update_now_playing(self):
        if self.playlist:
            filename = os.path.basename(self.playlist[self.current_index])
            self.now_playing.configure(text=f"Now Playing: {filename}")

if __name__ == "__main__":
    root = ctk.CTk()
    app = MusicPlayer(root)
    root.mainloop()

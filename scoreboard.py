import tkinter as tk
from tkinter import messagebox
import numpy as np
import sounddevice as sd

# ================== Startwerte ==================
home_goals = 0
away_goals = 0
running = False
paused = False
remaining_time = 0
total_seconds = 0
start_total_seconds = 0
start_minutes = 10
start_seconds = 0
blink = False
pause_blink = False
sound_played = False

# ================== Farben ==================
bg_color = "black"
home_color = "red"
away_color = "blue"
clock_color = "white"
pause_color = "yellow"

# ================== Skalierung ==================
def scale_w(root, factor):
    return int(root.winfo_screenwidth() * factor)

# ================== Sirene ==================
def sporthalle_sirene(duration=3, f_min=600, f_max=1200, rate=44100):
    t = np.linspace(0, duration, int(rate * duration))
    f = f_min + (f_max - f_min) * np.sin(2 * np.pi * 3 * t)
    signal = np.sin(2 * np.pi * f * t) * 0.3
    sd.play(signal, samplerate=rate)
    sd.wait()

# ================== Spielanzeige ==================
def start_game_ui():
    global root, home_label, away_label, clock_label, pause_label, running

    running = True
    root = tk.Tk()
    root.configure(bg=bg_color)
    root.attributes("-fullscreen", True)

    # ---- EXTREM große Fonts ----
    score_size = scale_w(root, 0.35)      # Tore
    clock_size = scale_w(root, 0.25)      # Uhr deutlich größer
    pause_size = scale_w(root, 0.18)
    bar_width = scale_w(root, 0.02)

    # ---- Grid Layout ----
    root.grid_rowconfigure(0, weight=8)
    root.grid_rowconfigure(1, weight=2)
    root.grid_columnconfigure(0, weight=1)
    root.grid_columnconfigure(1, weight=8)
    root.grid_columnconfigure(2, weight=1)

    # ---- Linker Balken (Heim) ----
    left_bar = tk.Frame(root, bg=home_color, width=bar_width)
    left_bar.grid(row=0, column=0, rowspan=2, sticky="ns")

    # ---- Rechter Balken (Gast) ----
    right_bar = tk.Frame(root, bg=away_color, width=bar_width)
    right_bar.grid(row=0, column=2, rowspan=2, sticky="ns")

    # ---- Heim-Tore ----
    home_label = tk.Label(root, text="0", font=("DS-Digital", score_size, "bold"),
                          fg=home_color, bg=bg_color)
    home_label.grid(row=0, column=1, sticky="w", padx=50)

    # ---- Gast-Tore ----
    away_label = tk.Label(root, text="0", font=("DS-Digital", score_size, "bold"),
                          fg=away_color, bg=bg_color)
    away_label.grid(row=0, column=1, sticky="e", padx=50)

    # ---- Uhr ----
    clock_label = tk.Label(root, text=f"{start_minutes:02d}:{start_seconds:02d}",
                           font=("DS-Digital", clock_size, "bold"),
                           fg=clock_color, bg=bg_color)
    clock_label.grid(row=1, column=1, sticky="nsew")

    # ---- Pause-Icon ----
    pause_label = tk.Label(root, text="⏸", font=("DS-Digital", pause_size),
                           fg=pause_color, bg=bg_color)
    pause_label.place(relx=0.5, rely=0.45, anchor="center")
    pause_label.place_forget()

    root.bind("<Key>", key_pressed)
    update_time()
    root.mainloop()

# ================== Zeitlogik ==================
def update_time():
    global remaining_time, blink, pause_blink, sound_played

    if running and remaining_time > 0:
        remaining_time -= 1
        m, s = divmod(remaining_time, 60)
        clock_label.config(text=f"{m:02d}:{s:02d}", fg=clock_color)

    elif paused:
        pause_blink = not pause_blink
        clock_label.config(fg=pause_color if pause_blink else clock_color)

    elif remaining_time == 0:
        blink = not blink
        clock_label.config(text="00:00", fg="red" if blink else "white")
        if not sound_played:
            sporthalle_sirene(duration=5)
            sound_played = True

    root.after(1000, update_time)

# ================== Tastatur ==================
def key_pressed(event):
    global home_goals, away_goals, running, paused, remaining_time, sound_played

    if event.char == "h":
        home_goals += 1
    elif event.char == "H":
        home_goals = max(0, home_goals - 1)
    elif event.char == "a":
        away_goals += 1
    elif event.char == "A":
        away_goals = max(0, away_goals - 1)

    elif event.keysym == "space":
        paused = not paused
        running = not paused
        if paused:
            pause_label.place(relx=0.5, rely=0.45, anchor="center")
        else:
            pause_label.place_forget()
            clock_label.config(fg=clock_color)

    elif event.char == "r":
        # Bestätigung für Reset
        if messagebox.askyesno("Reset bestätigen", "Countdown und Tore wirklich zurücksetzen?"):
            remaining_time = start_total_seconds
            clock_label.config(text=f"{start_minutes:02d}:{start_seconds:02d}", fg=clock_color)
            sound_played = False
            home_goals = 0
            away_goals = 0
            home_label.config(text=str(home_goals))
            away_label.config(text=str(away_goals))

    elif event.keysym == "Escape":
        root.attributes("-fullscreen", False)

    home_label.config(text=str(home_goals))
    away_label.config(text=str(away_goals))

# ================== Eingabe ==================
def start_countdown():
    global remaining_time, total_seconds, start_total_seconds, start_minutes, start_seconds

    try:
        start_minutes = int(entry_min.get())
        start_seconds = int(entry_sec.get())
        if start_minutes < 0 or start_seconds < 0 or start_seconds >= 60:
            raise ValueError
    except ValueError:
        label_input.config(text="Bitte gültige Minuten/Sekunden eingeben!")
        return

    total_seconds = start_minutes * 60 + start_seconds
    start_total_seconds = total_seconds
    remaining_time = total_seconds
    root_input.destroy()
    start_game_ui()

# ================== Eingabefenster ==================
root_input = tk.Tk()
root_input.configure(bg=bg_color)
root_input.title("Spielzeit einstellen")

font_input = ("Helvetica", 48)

label_input = tk.Label(root_input, text="Spielzeit einstellen:",
                       font=font_input, fg="white", bg=bg_color)
label_input.pack(pady=20)

frame_time = tk.Frame(root_input, bg=bg_color)
frame_time.pack()

entry_min = tk.Entry(frame_time, font=font_input, width=3, justify="center")
entry_min.pack(side="left")
entry_min.insert(0, "10")

tk.Label(frame_time, text=":", font=font_input, fg="white", bg=bg_color).pack(side="left")

entry_sec = tk.Entry(frame_time, font=font_input, width=3, justify="center")
entry_sec.pack(side="left")
entry_sec.insert(0, "00")

entry_min.focus()

tk.Button(root_input, text="START", font=font_input, command=start_countdown).pack(pady=20)

root_input.mainloop()

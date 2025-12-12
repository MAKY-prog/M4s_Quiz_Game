from tkinter import *
from data import questions
from tkinter import messagebox
import json
import csv
import os
import sys
import random
import pygame
import tkinter as tk
from tkinter import DISABLED, NORMAL


# --- Sound Management Class ---
class SoundManager:
    BGM_FILE = "bg.mp3"

    def __init__(self):
        # Initialize Pygame Mixer for sound
        self.sound_enabled = False
        if 'pygame.mixer' in sys.modules:
            try:
                # Initialize mixer with standard parameters
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
                self.sound_enabled = True

                # Load sound files if they exist (Checking existence helps prevent crashes)
                self.start_sound = pygame.mixer.Sound("arcade_start.wav") if os.path.exists(
                    "arcade_start.wav") else None
                self.correct_sound = pygame.mixer.Sound("correct.mp3") if os.path.exists(
                    "correct.mp3") else None
                self.incorrect_sound = pygame.mixer.Sound("wrong.mp3") if os.path.exists(
                    "wrong.mp3") else None
                self.yehey_sound = pygame.mixer.Sound("yehey.mp3") if os.path.exists("yehey.mp3") else None

                if os.path.exists(self.BGM_FILE):
                    pygame.mixer.music.load(self.BGM_FILE)
            except pygame.error as e:
                print(f"Pygame Mixer error: {e}")
                self.sound_enabled = False

    def play_bgm(self, volume=0.25):
        # Play background music loop
        if self.sound_enabled and pygame.mixer.get_init() and os.path.exists(
                self.BGM_FILE) and not pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(-1)

    def play_start(self):
        # Play game start sound
        if self.sound_enabled and self.start_sound:
            self.start_sound.set_volume(0.8)
            self.start_sound.play()

    def play_correct(self):
        # Play correct answer sound
        if self.sound_enabled and self.correct_sound:
            self.correct_sound.set_volume(0.8)
            self.correct_sound.play()

    def play_incorrect(self):
        # Play incorrect answer sound
        if self.sound_enabled and self.incorrect_sound:
            self.incorrect_sound.set_volume(0.8)
            self.incorrect_sound.play()

    def play_yehey(self):
        # Play end-of-game celebration sound
        if self.sound_enabled and self.yehey_sound:
            self.yehey_sound.set_volume(1.0)
            self.yehey_sound.play()

    def cleanup(self):
        # Stop music and quit mixer
        if self.sound_enabled and pygame.mixer.get_init():
            pygame.mixer.music.stop()


# --- Arcade Style Class ---
class ArcadeStyle:
    def __init__(self):
        self.GREEN_BG = "#88CC88"
        self.GREEN_ACCENT_LIGHT = "#55AA55"
        self.GREEN_ACCENT_DARK = "#369D36"
        self.GREEN_TEXT_DEEP = "#0f4006"
        self.WHITE_TEXT = "#FFFFFF"

        self.ARCADE_BG = self.GREEN_BG
        self.ARCADE_TEXT = self.GREEN_TEXT_DEEP
        self.ARCADE_ACCENT = self.GREEN_ACCENT_LIGHT
        self.ARCADE_BORDER = self.GREEN_ACCENT_DARK
        self.FONT_FAMILY = ("Consolas", "Courier New")

    def get_font(self, size, style="normal"):
        return (self.FONT_FAMILY, size, style)


# --- Scoreboard Widget Class (Displays Top 3) ---
class ScoreboardFrame(Frame):
    def __init__(self, parent, arcade_style, high_scores, total_questions, **kwargs):
        super().__init__(parent, **kwargs)
        self.style = arcade_style
        self.high_scores = high_scores
        self.total_questions = total_questions
        self.config(bg=self.style.ARCADE_BORDER, bd=5, relief=FLAT,
                    highlightbackground=self.style.GREEN_ACCENT_LIGHT, highlightthickness=2)
        self._create_widgets()

    def _create_widgets(self):
        header = Label(self, text="HIGH SCORE [LEADERBOARD]", font=self.style.get_font(18, "bold"),
                       bg=self.style.ARCADE_BORDER, fg=self.style.WHITE_TEXT)
        header.grid(row=0, column=0, columnspan=3, pady=10, padx=20, sticky="ew")

        # Displays only the top 3 scores
        if self.high_scores:
            for i, record in enumerate(self.high_scores[:3]):
                Label(self, text=f"{i + 1}.", font=self.style.get_font(14), bg=self.style.ARCADE_BORDER, fg=self.style.WHITE_TEXT).grid(row=i + 1, column=0, padx=(20, 5), pady=2, sticky=W)
                Label(self, text=f"{record.get('name', 'USER_N/A')}", font=self.style.get_font(14), bg=self.style.ARCADE_BORDER, fg=self.style.GREEN_TEXT_DEEP).grid(row=i + 1, column=1, padx=5, pady=2, sticky=W)
                score_text = f"SCORE: {record.get('score', 0)}/{record.get('total', self.total_questions)}"
                Label(self, text=score_text, font=self.style.get_font(14), bg=self.style.ARCADE_BORDER, fg=self.style.WHITE_TEXT).grid(row=i + 1, column=2, padx=(5, 20), pady=2, sticky=E)
        else:
            Label(self, text="[ NO DATA ] INSERT NAME TO PLAY!", font=self.style.get_font(14), bg=self.style.ARCADE_BORDER, fg=self.style.WHITE_TEXT).grid(row=1, column=0, columnspan=3, pady=10, padx=20)

        self.grid_columnconfigure(1, weight=1)


# --- Main Quiz Application Class ---
class Quiz:

    def __init__(self):
        self.style = ArcadeStyle()
        self.pause_overlay = None
        # Define your game background color here
        self.game_bg_color = "#abcdef"

        def record_player_score(self):
            import os
            filename = os.path.expanduser("~\\Desktop\\players_scores.csv")  # Save to Desktop
            try:
                file_exists = os.path.isfile(filename)
                with open(filename, mode='a', newline='') as file:
                    writer = csv.writer(file)
                    if not file_exists:
                        # Write header if file does not exist
                        writer.writerow(["Name", "Score", "Total Questions"])
                    writer.writerow([self.username, self.score, self.total_questions])
            except PermissionError:
                messagebox.showerror("Error", "Cannot write to file. Please close any programs using the file.")

        # Tkinter window setup
        self.window = Tk()
        self.window.title("M4s Quiz")
        self.window.configure(bg=self.style.ARCADE_BG)
        window_width = 800
        window_height = 800
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        center_x = int(screen_width / 2 - window_width / 2)
        center_y = int(screen_height / 2 - window_height / 2)
        self.window.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        self.window.resizable(False, False)

        self.window.protocol("WM_DELETE_WINDOW", self._on_closing)

        # Quiz state and data
        self.questions = questions
        self.total_questions = len(self.questions)
        self.idx, self.score = 0, 0
        self.username = ""

        self.TIMER_DURATION = 15
        self.TRANSITION_DELAY = 2520
        self.SPLASH_DURATION = 5000  # 5000 milliseconds = 5 seconds
        self.time_left = self.TIMER_DURATION
        self.timer_job = None  # Stores the after() ID
        self.animation_job = None  # Stores the splash screen animation after() ID
        self.paused = False  # Flag to indicate if the game is paused

        # Widget references
        self.var = StringVar()
        self.name_entry = None
        self.current_frame = None
        self.feedback_label = None
        self.answer_entry = None
        self.submit_button = None
        self.error_label = None
        self.radio_buttons = []
        self.timer_label = None
        self.loading_label = None  # Reference for animated text
        self.loading_canvas = None  # Reference for loading bar canvas
        self.progress_rect = None  # Reference for loading bar rectangle
        self.pause_button = None

        # High Score setup
        self.score_file = "M4s_final_score.json"
        self.high_scores = self._load_scores()

        # Sound initialization
        self.sound = SoundManager()
        self.sound.play_bgm(volume=0.25)

        # START WITH THE SPLASH SCREEN
        self.show_splash_screen()
        self.window.mainloop()

    def _on_closing(self):
        self._stop_timer()
        if self.animation_job:
            self.window.after_cancel(self.animation_job)
        self.sound.cleanup()
        self.window.destroy()

    # --- Timer Methods ---

    def _start_timer(self):
        """Start the countdown for the current question."""
        self._stop_timer()
        # Do not reset self.time_left here
        # But ensure it exists
        if not hasattr(self, 'self.time_left'):
            self.time_left = self.TIMER_DURATION
        # Update label
        if self.timer_label:
            self.timer_label.config(text=f"TIME: {self.time_left:02d}", fg=self.style.WHITE_TEXT)
        # Start countdown
        self.timer_job = self.window.after(1000, self._countdown)
    def _stop_timer(self):
        """Cancels the current countdown job. CRITICAL FOR RESTART."""
        if self.timer_job:
            self.window.after_cancel(self.timer_job)
            self.timer_job = None

    def _countdown(self):
        """Handles the second-by-second countdown."""
        if self.paused:
            return  # Do nothing if the game is paused
        if self.time_left > 0:
            self.time_left -= 1
            if self.timer_label:
                color = "#FF3333" if self.time_left <= 5 else self.style.WHITE_TEXT
                self.timer_label.config(text=f"TIME: {self.time_left:02d}", fg=color)

            self.timer_job = self.window.after(1000, self._countdown)
        else:
            # Time's up! Force submission
            self._stop_timer()

            if self.idx is not None and self.idx in range(self.total_questions):
                if self.feedback_label:
                    self.feedback_label.config(text="TIME'S UP! AUTOMATIC MISS!", fg="#CC5555",
                                                font=self.style.get_font(20, "bold"))

                # Disable input and buttons
                q = self.questions[self.idx]
                if q["type"] == "mcq":
                    for btn in self.radio_buttons:
                        btn.config(state=DISABLED)
                else:
                    if self.answer_entry:
                        self.answer_entry.config(state=DISABLED)

                if self.submit_button:
                    self.submit_button.config(state=DISABLED)
                if hasattr(self, 'skip_button'):
                    self.skip_button.config(state=DISABLED)

                self.sound.play_incorrect()

                # Load next question after the delay
                self.window.after(self.TRANSITION_DELAY, self.load_question_after_feedback)

    # --- Pause Functionality ---
    def toggle_pause(self):
        """Toggles the pause state of the game."""
        self.paused = not self.paused
        if self.paused:
            self._stop_timer()
            self.pause_button.config(text="RESUME")
        else:
            self.timer_job = self.window.after(1000, self._countdown)  # Restart countdown
            self.pause_button.config(text="PAUSE")

    # --- High Score Methods ---
    def _load_scores(self):
        if os.path.exists(self.score_file):
            try:
                with open(self.score_file, "r") as f:
                    scores = json.load(f)
                    # Sort scores from highest to lowest
                    scores.sort(key=lambda x: x.get('score', 0), reverse=True)
                    return scores
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []

    def _save_scores(self):
        # Always sort scores descending before saving
        self.high_scores.sort(key=lambda item: item.get('score', 0), reverse=True)
        try:
            with open(self.score_file, "w") as f:
                json.dump(self.high_scores, f, indent=4)
        except Exception:
            pass

    def add_score(self):
        new_score = {"name": self.username, "score": self.score, "total": self.total_questions}
        self.high_scores.append(new_score)
        self._save_scores()

    # --- Widget Creators (FIXED 'bg' CONFLICT) ---
    def create_arcade_label(self, parent, text, font_size, color=None, style="normal", **kwargs):
        """
        Creates an arcade-styled Label. Sets default BG color
        ONLY if the caller does not provide 'bg' or 'background' in kwargs.
        """
        if 'bg' not in kwargs and 'background' not in kwargs:
            kwargs['bg'] = self.style.ARCADE_BG

        return Label(parent, text=text,
                     font=self.style.get_font(font_size, style),
                     fg=color or self.style.ARCADE_TEXT,
                     **kwargs)

    def create_arcade_button(self, parent, text, command, color=None):
        fg_color = color if color else self.style.GREEN_TEXT_DEEP
        bg_color = self.style.GREEN_ACCENT_LIGHT
        return Button(parent, text=f"{text}", command=command, font=self.style.get_font(16, "bold"), bg=bg_color,
                      fg=fg_color, activebackground=self.style.GREEN_ACCENT_DARK,
                      activeforeground=self.style.WHITE_TEXT, relief=RAISED, bd=4, padx=15, pady=8,
                      highlightbackground=self.style.GREEN_TEXT_DEEP, highlightthickness=2)

    def create_arcade_radiobutton(self, parent, text, variable, value):
        return Radiobutton(parent, text=text, variable=variable, value=value, font=self.style.get_font(14),
                           bg=self.style.ARCADE_BG, fg=self.style.ARCADE_TEXT,
                           selectcolor=self.style.GREEN_ACCENT_DARK, activebackground=self.style.GREEN_ACCENT_LIGHT,
                           activeforeground=self.style.GREEN_TEXT_DEEP, indicatoron=0, width=35, padx=10, pady=8,
                           relief=FLAT, bd=2, highlightthickness=1,
                           highlightbackground=self.style.GREEN_ACCENT_DARK)

    # --- Screen Management (INCLUDING ANIMATION) ---

    def clear(self):
        self._stop_timer()
        if self.animation_job:
            self.window.after_cancel(self.animation_job)
            self.animation_job = None
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = Frame(self.window, bg=self.style.ARCADE_BG, padx=20, pady=20)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_columnconfigure(0, weight=1)
        self.timer_label = None  # Reset reference

    def show_splash_screen(self):
        """Displays the opening logo/loading screen with a progress bar animation."""
        self.clear()

        # Configure the frame for the splash screen - using a deep color for impact
        splash_frame = Frame(self.current_frame, bg=self.style.GREEN_TEXT_DEEP)
        splash_frame.pack(fill="both", expand=True)

        self.create_arcade_label(splash_frame, text="<< M4S QUIZ PRESENTS >>",
                                font_size=24, color=self.style.WHITE_TEXT, style="bold",
                                bg=self.style.GREEN_TEXT_DEEP).pack(pady=(200, 10))

        # Title/Logo text
        self.create_arcade_label(splash_frame, text="-- ARCADE EDITION --",
                                font_size=36, color=self.style.GREEN_BG, style="bold",
                                bg=self.style.GREEN_TEXT_DEEP).pack(pady=20)

        # --- Loading Progress Bar ---
        self.loading_canvas = Canvas(splash_frame, width=500, height=30, bg=self.style.GREEN_ACCENT_DARK,
                                     highlightthickness=0)
        self.loading_canvas.pack(pady=10)
        self.progress_rect = self.loading_canvas.create_rectangle(0, 0, 0, 30, fill=self.style.GREEN_BG, outline="")

        # Loading/Copyright text
        self.loading_label = self.create_arcade_label(splash_frame, text="INITIALIZING...",
                                font_size=14, color=self.style.GREEN_BG,
                                bg=self.style.GREEN_TEXT_DEEP, justify=CENTER)
        self.loading_label.pack(pady=(5, 20))

        # Initialize animation state
        self.animation_step = 0
        self.total_steps = 50  # 50 steps * 100ms delay = 5000ms (5 seconds)
        self.animate_loading_line()

        # Schedule the transition to the name screen after the specified duration
        self.window.after(self.SPLASH_DURATION, self.stop_animation_and_show_name_screen)

    def animate_loading_line(self):
        """Updates the progress bar and the text every 100ms."""
        if self.animation_step <= self.total_steps:
            # 1. Calculate new width for the bar
            canvas_width = 500
            new_width = (self.animation_step / self.total_steps) * canvas_width

            # 2. Update the canvas rectangle
            self.loading_canvas.coords(self.progress_rect, 0, 0, new_width, 30)

            # 3. Update the text (just for visual flair)
            percent = int((self.animation_step / self.total_steps) * 100)

            if self.animation_step < 10:
                text = f"INITIALIZING... [{percent}%]"
            elif self.animation_step < 40:
                text = f"LOADING GAME DATA... [{percent}%]"
            else:
                text = f"READY TO PLAY! PRESS START! [{percent}%]"

            self.loading_label.config(text=text)

            self.animation_step += 1
            # Update every 100ms (10 times faster than before for smooth movement)
            self.animation_job = self.window.after(100, self.animate_loading_line)

    def stop_animation_and_show_name_screen(self):
        """Stops the loading animation job and proceeds to the next screen."""
        if self.animation_job:
            self.window.after_cancel(self.animation_job)
            self.animation_job = None

        self.show_name_screen()
        self.high_scores = self._load_scores()
        top_scores = self.high_scores[:3]  # Take only top 3 scores
        scoreboard = ScoreboardFrame(self.current_frame, self.style, top_scores, self.total_questions)

    def show_name_screen(self):
        """Displays the player entry screen after the splash screen."""
        self.clear()
        self.sound.play_start()

        self.create_arcade_label(self.current_frame, text="M4S QUIZ GAME!", font_size=30,
                                color=self.style.GREEN_TEXT_DEEP, style="bold").grid(row=0, column=0, pady=(20, 10))
        self.create_arcade_label(self.current_frame, text="PLAYER ENTRY SCREEN", font_size=18,
                                color=self.style.ARCADE_TEXT).grid(row=1, column=0, pady=(0, 20))

        # This loads all scores, but ScoreboardFrame will only display the top 3
        self.high_scores = self._load_scores()
        scoreboard = ScoreboardFrame(self.current_frame, self.style, self.high_scores, self.total_questions)
        scoreboard.grid(row=2, column=0, pady=20, padx=40, sticky="ew")

        input_frame = Frame(self.current_frame, bg=self.style.ARCADE_BG)
        input_frame.grid(row=3, column=0, pady=20)

        self.create_arcade_label(input_frame, text="ENTER YOUR NAME:", font_size=16).grid(row=0, column=0,
                                                                                           pady=(0, 5))

        self.name_entry = Entry(input_frame, font=self.style.get_font(18), bg=self.style.GREEN_BG,
                                fg=self.style.GREEN_TEXT_DEEP, insertbackground=self.style.GREEN_TEXT_DEEP, bd=2,
                                relief=SUNKEN, highlightthickness=2, highlightbackground=self.style.GREEN_ACCENT_DARK,
                                width=20)
        self.name_entry.grid(row=1, column=0, pady=10)
        self.name_entry.insert(0, self.username)
        self.name_entry.bind('<Return>', lambda event: self.start_quiz())

        self.error_label = self.create_arcade_label(input_frame, text="", font_size=14,
                                                    color=self.style.GREEN_TEXT_DEEP)
        self.error_label.grid(row=2, column=0, pady=10)

        # Triangular Button Layout
        button_frame = Frame(self.current_frame, bg=self.style.ARCADE_BG)
        button_frame.grid(row=4, column=0, pady=(30, 20)) # Increased pady of the button_frame

        self.create_arcade_button(button_frame, text="START GAME", command=self.start_quiz,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=0, column=1, padx=20) # Center

        self.create_arcade_button(button_frame, text="HOW TO PLAY", command=self.show_help_screen,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=1, column=0, padx=20, pady=(10,0))  # Left, added pady

        self.create_arcade_button(button_frame, text="LEADERBOARD", command=self.show_full_leaderboard,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=1, column=2, padx=20, pady=(10,0))  # Right, added pady

        self.current_frame.grid_columnconfigure(0, weight=2)
        button_frame.grid_columnconfigure(0, weight=2) # Distribute space
        button_frame.grid_columnconfigure(1, weight=2)
        button_frame.grid_columnconfigure(2, weight=2)

    def show_help_screen(self):
        self.clear()

        self.create_arcade_label(self.current_frame, text="INSTRUCTIONS: HOW TO PLAY", font_size=28,
                                color=self.style.GREEN_TEXT_DEEP, style="bold").grid(row=0, column=0,
                                                                                       pady=(40, 20))

        help_text = """
        WELCOME, PLAYER! GOOD LUCK!
        1. ENTER YOUR NAME: Type your name (max 8 characters) on the main screen.

        2. QUESTION TYPES:
            - MULTIPLE CHOICE: Select one option using the radio buttons.
            - IDENTIFICATION:Type your answer in the entry box.
            - FILL IN THE BLANK: Complete the words

        3. SCORING: You get +1 point for every correct answer.
            Incorrect answers show the correct answer but cost no points.

        4. TIMER: You have {0} seconds to answer each question. If time runs out,
            it counts as a miss.

        5. FINISH: Complete all {1} questions to see your final score
            and check the leaderboard.

        6. SKIP BUTTON: Use the SKIP button to move the current question to the end
            of the queue. You will return to it after answering all other questions.
        """.format(self.TIMER_DURATION, self.total_questions)

        # Reduced vertical padding for a tighter layout
        help_label = Label(self.current_frame, text=help_text, font=self.style.get_font(14),
                           bg=self.style.ARCADE_BG, fg=self.style.ARCADE_TEXT, justify=LEFT, padx=30, pady=10)
        help_label.grid(row=1, column=0, pady=20, sticky="ew")

        # Reduced pady for the "BACK TO START" button
        self.create_arcade_button(self.current_frame, text="BACK TO START", command=self.show_name_screen,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=2, column=0, pady=10)

        self.current_frame.grid_columnconfigure(0, weight=1)

# --- Leaderboard Display with Full Name ---

    def show_full_leaderboard(self):
        """Displays the full leaderboard with all scores."""
        self.clear()

        self.create_arcade_label(self.current_frame, text="FULL LEADERBOARD", font_size=28,
                                color=self.style.GREEN_TEXT_DEEP, style="bold").grid(row=0, column=0,
                                                                                pady=(40, 20))

        # Leaderboard Container Frame
        leaderboard_container = Frame(self.current_frame, bg=self.style.ARCADE_BORDER, bd=5, relief=FLAT,
                                    highlightbackground=self.style.GREEN_ACCENT_LIGHT, highlightthickness=2)
        leaderboard_container.grid(row=1, column=0, pady=20, padx=40, sticky="ew")

        leaderboard_frame = Frame(leaderboard_container, bg=self.style.ARCADE_BG)
        leaderboard_frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.high_scores = self._load_scores()

        if self.high_scores:
            # Sort scores in descending order
            sorted_scores = sorted(self.high_scores, key=lambda x: x.get('score', 0), reverse=True)

            for i, record in enumerate(sorted_scores):
                name = record.get('name', 'USER_N/A')
                score = record.get('score', 0)
                total = record.get('total', self.total_questions)
                score_text = f"SCORE: {score}/{total}"

                # Use the full name directly
                name_display = name

                # Create a frame for each score entry
                entry_frame = Frame(leaderboard_frame, bg=self.style.GREEN_BG)
                entry_frame.grid(row=i, column=0, sticky="ew", padx=10, pady=5)

                # Number
                Label(entry_frame, text=f"{i + 1}.", font=self.style.get_font(14),
                    bg=self.style.GREEN_BG, fg=self.style.WHITE_TEXT).grid(row=0, column=0, padx=(0, 5), sticky="w")

                # Full Name
                Label(entry_frame, text=name_display, font=self.style.get_font(14),
                    bg=self.style.GREEN_BG, fg=self.style.WHITE_TEXT).grid(row=0, column=1, padx=(0, 10), sticky="w")

                # Score
                Label(entry_frame, text=score_text, font=self.style.get_font(14),
                    bg=self.style.GREEN_BG, fg=self.style.WHITE_TEXT).grid(row=0, column=2, sticky="e", padx=(100,0))
                entry_frame.columnconfigure(2, weight=1)
        else:
            self.create_arcade_label(leaderboard_frame, text="No scores yet!", font_size=16).grid(row=0, column=0,
                                                                                                pady=10)

        # Buttons
        button_frame = Frame(self.current_frame, bg=self.style.ARCADE_BG)
        button_frame.grid(row=2, column=0, pady=20)
        self.create_arcade_button(button_frame, text="BACK TO START", command=self.show_name_screen,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=0, column=0, padx=20)
        self.create_arcade_button(button_frame, text="EXPORT TO CSV", command=self.save_scores_to_csv,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=0, column=2, padx=20, pady=10)

        self.current_frame.grid_columnconfigure(0, weight=1)
        leaderboard_frame.grid_columnconfigure(0, weight=1)
        leaderboard_container.grid_columnconfigure(0, weight=1)


    def clear_all_scores(self):
        """Clears all high scores and updates the display."""
        result = messagebox.askyesno("Clear All Scores", "Are you sure you want to clear all high scores? This cannot be undone.")
        if result:
            self.high_scores = []  # Clear the high scores list
            self._save_scores()  # Save the empty list to the file
            self.show_full_leaderboard()  # Refresh the leaderboard display

    def toggle_pause(self):
        """Toggles the pause state of the game."""
        self.paused = not self.paused
        if self.paused:
            self._stop_timer()
            self.disable_widgets(self.current_frame, exclude_widget=self.pause_button)
            self.pause_button.config(text="RESUME")  # Change button to RESUME
            self.show_pause_overlay()
        else:
            self.enable_widgets(self.current_frame, exclude_widget=self.pause_button)
            self.timer_job = self.window.after(1000, self._countdown)
            self.pause_button.config(text="PAUSE")  # Change button back to PAUSE
            self.hide_pause_overlay()

    def start_quiz(self):
        """Prepares state for a fresh game, filters questions, and loads the first question."""
        # 1. Reset core variables for a new game
        self.score = 0
        if self.name_entry:
            self.username = self.name_entry.get().strip().upper()

        # Input validation

    def start_quiz(self):
        """Prepares state for a new game, filters questions, and loads the first question."""
        # Reset core variables
        self.score = 0
        if self.name_entry:
            self.username = self.name_entry.get().strip().upper()

        # Validate username
        if not self.username or len(self.username) > 8:
            msg = "Player initials are required (max 8 chars)."
            messagebox.showerror("INPUT ERROR", msg)
            if self.error_label:
                self.error_label.config(text="!!! INITIALS REQUIRED (MAX 8 CHARS) !!!",
                                        fg=self.style.GREEN_TEXT_DEEP)
            return

        if self.error_label:
            self.error_label.config(text="")

        # Shuffle the full questions list (which already contains 90 questions)
        random.shuffle(questions)

        # Select only the first 30 questions for this game session
        self.questions = questions[:30]

        # Set total questions
        self.total_questions = len(self.questions)

        # Create a question queue (shuffle order)
        self.question_queue = list(range(self.total_questions))
        random.shuffle(self.question_queue)

        if not self.question_queue:
            messagebox.showinfo("Error", "No questions available.")
            return

        # Load the first question
        self.idx = self.question_queue.pop(0)

        # Play start sound and load question
        self.sound.play_start()
        self.load_question()

    def skip_question(self):
        # FIX: Stop the timer and cancel any pending after job to prevent sequence override
        self._stop_timer()

        # 1. Add the current question's index back to the queue (at the end)
        self.question_queue.append(self.idx)

        # 2. Check if the queue is empty
        if not self.question_queue:
            self.show_result()
            return

        # 3. Load the next question from the queue
        self.idx = self.question_queue.pop(0)

        self.load_question()

    def load_question(self):
        self.clear()
        # Reset timer duration for this question
        self.time_left = self.TIMER_DURATION
        # Then start the timer
        self._start_timer()
        self.radio_buttons = []

        if self.idx is None:
            self.show_result()
            return

        q = self.questions[self.idx]

        # Header Frame: Score/Question Count/TIMER
        header_frame = Frame(self.current_frame, bg=self.style.GREEN_ACCENT_DARK, bd=1, relief=FLAT)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 30))

        answered_count = self.total_questions - len(self.question_queue) - 1
        status_text = f"Q: {answered_count + 1}/{self.total_questions}"
        if len(self.question_queue) > 0:
            status_text += f" ({len(self.question_queue)} left)"

        Label(header_frame, text=f"PLAYER: {self.username.upper()}", font=self.style.get_font(14),
              bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT).grid(row=0, column=0, sticky=W, padx=15,
                                                                                pady=8)
        Label(header_frame, text=status_text, font=self.style.get_font(14, "bold"),
              bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT).grid(row=0, column=1, padx=15, pady=8)
        Label(header_frame, text=f"SCORE: {self.score}", font=self.style.get_font(14),
              bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT).grid(row=0, column=3, sticky=E, padx=15,
                                                                                pady=8)

        self.timer_label = Label(header_frame, text=f"TIME: {self.time_left:02d}",
                                 font=self.style.get_font(14, "bold"), bg=self.style.GREEN_ACCENT_DARK,
                                 fg=self.style.WHITE_TEXT)
        self.timer_label.grid(row=0, column=2, padx=15, pady=8)

        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(3, weight=1)

        self._start_timer()  # Timer starts HERE

        # Main Question Box
        question_box = Frame(self.current_frame, bg=self.style.GREEN_ACCENT_DARK, bd=4, relief=RAISED,
                             highlightbackground=self.style.GREEN_ACCENT_LIGHT, highlightthickness=1)
        question_box.grid(row=1, column=0, pady=10, padx=40, sticky="ew")

        content_frame = Frame(question_box, bg=self.style.ARCADE_BG, padx=10, pady=10)
        content_frame.pack(fill='both', expand=True)

        if q["type"] == "mcq":
            type_text, instruction_text = "MULTIPLE CHOICE", "INSTRUCTION: SELECT ONE (1) OPTION."
        elif q["type"] == "fill":
            type_text, instruction_text = "COMPLETE THE WORD", "INSTRUCTION: TYPE THE MISSING WORD(S)."
        else:
            type_text, instruction_text = "IDENTIFICATION", "INSTRUCTION: TYPE THE CORRECT ANSWER."

        self.create_arcade_label(content_frame, text=instruction_text, font_size=14,
                                color=self.style.GREEN_TEXT_DEEP, style="bold").grid(row=0, column=0, pady=(10, 5))
        self.create_arcade_label(content_frame, text=type_text, font_size=18, color=self.style.GREEN_TEXT_DEEP,
                                style="bold").grid(row=1, column=0, pady=(10, 5))

        self.create_arcade_label(content_frame, text=q["q"], font_size=18, wraplength=620, justify=CENTER).grid(row=2,
                                                                                                                    column=0,
                                                                                                                    pady=10)

        answer_frame = Frame(content_frame, bg=self.style.ARCADE_BG)
        answer_frame.grid(row=3, column=0, pady=20, sticky="ew")
        answer_frame.grid_columnconfigure(0, weight=1)

        # --- MCQ Layout ---
        if q["type"] == "mcq":
            self.var.set("")

            option_container = Frame(answer_frame, bg=self.style.ARCADE_BG)
            option_container.grid(row=0, column=0, sticky="ew")

            option_container.grid_columnconfigure(0, weight=1)
            option_container.grid_columnconfigure(1, weight=1)

            WRAP_LENGTH = 300

            for i, opt in enumerate(q["opts"]):

                row_index = i // 2  # 0, 0, 1, 1
                col_index = i % 2  # 0, 1, 0, 1

                button_text = f"{chr(65 + i)}. {opt}"

                radio_btn = Radiobutton(option_container,
                                        text=button_text,
                                        variable=self.var,
                                        value=opt,
                                        font=self.style.get_font(14),
                                        bg=self.style.GREEN_ACCENT_LIGHT,
                                        fg=self.style.GREEN_TEXT_DEEP,
                                        selectcolor=self.style.GREEN_ACCENT_DARK,
                                        activebackground=self.style.GREEN_ACCENT_DARK,
                                        activeforeground=self.style.GREEN_TEXT_DEEP,
                                        indicatoron=0,
                                        anchor=W,
                                        wraplength=WRAP_LENGTH,
                                        padx=15, pady=8,
                                        relief=FLAT, bd=2,
                                        highlightthickness=1,
                                        highlightbackground=self.style.GREEN_ACCENT_DARK)

                right_pad = 20 if col_index == 0 else 5

                radio_btn.grid(row=row_index, column=col_index, sticky="nsew", padx=(5, right_pad), pady=5)

                self.radio_buttons.append(radio_btn)

            self.answer_entry = None
        # --- End MCQ ---
        else:
            self.answer_entry = Entry(answer_frame, font=self.style.get_font(18), width=30,
                                      bg=self.style.GREEN_BG, fg=self.style.GREEN_TEXT_DEEP,
                                      insertbackground=self.style.GREEN_TEXT_DEEP, bd=2, relief=SUNKEN,
                                      highlightthickness=2, highlightbackground=self.style.GREEN_ACCENT_DARK)
            self.answer_entry.grid(row=0, column=0, pady=15)
            self.answer_entry.bind('<Return>', lambda event: self.next_question())
            self.answer_entry.focus_set()

        content_frame.grid_columnconfigure(0, weight=1)

        self.feedback_label = self.create_arcade_label(self.current_frame, text="", font_size=16,
                                                       color=self.style.GREEN_TEXT_DEEP)
        self.feedback_label.grid(row=2, column=0, pady=(10, 5))

        button_frame = Frame(self.current_frame, bg=self.style.ARCADE_BG)
        button_frame.grid(row=3, column=0, pady=10)

        is_last_question = len(self.question_queue) == 0

        # Buttons
        self.submit_button = self.create_arcade_button(button_frame, text="SUBMIT", command=self.next_question,
                                                       color=self.style.GREEN_TEXT_DEEP)
        self.submit_button.grid(row=0, column=0, padx=20)

        self.skip_button = self.create_arcade_button(button_frame, text="SKIP", command=self.skip_question,
                                                     color=self.style.GREEN_TEXT_DEEP)

        # Hide skip button if last question
        if is_last_question:
            self.skip_button.grid_remove()
        else:
            self.skip_button.grid(row=0, column=1, padx=20)

        # Create pause button
        self.pause_button = self.create_arcade_button(button_frame, text="PAUSE", command=self.toggle_pause,
                                                      color=self.style.GREEN_TEXT_DEEP)
        self.pause_button.grid(row=0, column=2, padx=20)

        self.current_frame.grid_columnconfigure(0, weight=1)

    def load_question_after_feedback(self):
        self._stop_timer()

        if self.question_queue:
            self.idx = self.question_queue.pop(0)
            self.load_question()
        else:
            self.idx = None
            self.show_result()

    def next_question(self, event=None):
        print("Next question invoked")  # Keep for debugging

        if self.idx is None or self.idx not in range(self.total_questions):
            self.show_result()
            return

        self._stop_timer()

        q = self.questions[self.idx]
        correct_answer = str(q["a"]).strip()

        is_correct = False
        submitted_answer = ""
        user_answered = True

        if self.submit_button is None:
            return

        # --- Validation Logic ---
        if q["type"] == "mcq":
            submitted_answer = self.var.get()
            if not submitted_answer:
                user_answered = False
            elif submitted_answer == correct_answer:
                is_correct = True
        else:
            try:
                submitted_answer = self.answer_entry.get().strip() if self.answer_entry else ""
            except AttributeError:
                submitted_answer = ""

            if not submitted_answer:
                user_answered = False
            elif submitted_answer.lower() == correct_answer.lower():
                is_correct = True

        # Handle no answer
        if not user_answered:
            if self.time_left > 0:
                self.feedback_label.config(text="!!! ENTER/SELECT AN ANSWER !!!", fg="#FF3333",
                                           font=self.style.get_font(18, "bold"))
                self.submit_button.config(state=NORMAL)
                self.skip_button.config(state=NORMAL)
                self._start_timer()
            return

        self.submit_button.config(state=DISABLED)
        if hasattr(self, 'skip_button'):
            self.skip_button.config(state=DISABLED)

        # Disable input options
        if q["type"] == "mcq":
            for btn in self.radio_buttons:
                btn.config(state=DISABLED)
        else:
            if self.answer_entry:
                self.answer_entry.config(state=DISABLED)

        # Feedback
        if is_correct:
            feedback_text = "HIT! +1 POINT!"
            self.score += 1
            feedback_color = self.style.GREEN_TEXT_DEEP
            self.sound.play_correct()
        else:
            feedback_color = "#CC5555"
            self.sound.play_incorrect()
            if self.time_left == 0:
                feedback_text = f"TIME'S UP! CORRECT: {correct_answer.upper()}"
            else:
                feedback_text = f"MISS! CORRECT: {correct_answer.upper()}"

        self.feedback_label.config(text=feedback_text, fg=feedback_color, font=self.style.get_font(20, "bold"))

        # Schedule next question after 2 seconds
        self.window.after(2000, self.load_question_after_feedback)

    def add_score(self):
        new_score = {
            "name": self.username,        # Full name ng player
            "score": self.score,
            "total": self.total_questions
        }
        self.high_scores.append(new_score)
        self._save_scores()

    def show_result(self):
        self._stop_timer()  # Stop the timer just in case
        self.sound.play_yehey()

        self.add_score()
        self.record_player_score()  # Record the score into CSV

        self.clear()  # Calls _stop_timer() again, ensuring no leftover jobs

        if self.score == self.total_questions:
            final_message, color = "PERFECT SCORE! NEW HIGH SCORE!", self.style.GREEN_TEXT_DEEP
        elif self.score > self.total_questions / 2:
            final_message, color = "GOOD GAME! YOU WIN!", self.style.GREEN_ACCENT_DARK
        else:
            final_message, color = "GAME OVER. TRY AGAIN!", self.style.GREEN_TEXT_DEEP

        self.create_arcade_label(self.current_frame, text=final_message, font_size=28, color=color,
                                style="bold").grid(row=0, column=0, pady=(40, 20))
        self.create_arcade_label(self.current_frame, text=f"PLAYER: {self.username.upper()}", font_size=18).grid(
            row=1, column=0, pady=(0, 10))
        self.create_arcade_label(self.current_frame, text=f"FINAL SCORE:", font_size=20).grid(row=2, column=0, pady=10)

        score_text = f"{self.score} / {self.total_questions}"
        self.create_arcade_label(self.current_frame, text=score_text, font_size=50, color=color,
                                style="bold").grid(row=3, column=0, pady=30)

        self.create_arcade_button(self.current_frame, text="PLAY AGAIN", command=self.show_name_screen,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=4, column=0, pady=30)
        self.create_arcade_button(self.current_frame, text="EXIT GAME", command=self._on_closing,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=5, column=0, pady=10)

        self.current_frame.grid_columnconfigure(0, weight=1)

    def show_full_leaderboard(self):
        """Displays the full leaderboard with all scores."""
        self.clear()

        self.create_arcade_label(self.current_frame, text="FULL LEADERBOARD", font_size=28,
                                color=self.style.GREEN_TEXT_DEEP, style="bold").grid(row=0, column=0,
                                                                                pady=(40, 20))

        # Leaderboard Container Frame
        leaderboard_container = Frame(self.current_frame, bg=self.style.ARCADE_BORDER, bd=5, relief=FLAT,
                                    highlightbackground=self.style.GREEN_ACCENT_LIGHT, highlightthickness=2)
        leaderboard_container.grid(row=1, column=0, pady=20, padx=40, sticky="ew")

        leaderboard_frame = Frame(leaderboard_container, bg=self.style.ARCADE_BG)
        leaderboard_frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.high_scores = self._load_scores()

        if self.high_scores:
            # Sort scores in descending order
            sorted_scores = sorted(self.high_scores, key=lambda x: x.get('score', 0), reverse=True)

            for i, record in enumerate(sorted_scores):
                name = record.get('name', 'USER_N/A')  # Full name stored here
                score = record.get('score', 0)
                total = record.get('total', self.total_questions)
                score_text = f"SCORE: {score}/{total}"

                # Use the full name directly
                name_display = name

                # Create a frame for each score entry
                entry_frame = Frame(leaderboard_frame, bg=self.style.GREEN_BG)
                entry_frame.grid(row=i, column=0, sticky="ew", padx=10, pady=5)

                # Number
                Label(entry_frame, text=f"{i + 1}.", font=self.style.get_font(14),
                    bg=self.style.GREEN_BG, fg=self.style.WHITE_TEXT).grid(row=0, column=0, padx=(0, 5), sticky="w")

                # Full Name
                Label(entry_frame, text=name_display, font=self.style.get_font(14),
                    bg=self.style.GREEN_BG, fg=self.style.WHITE_TEXT).grid(row=0, column=1, padx=(0, 10), sticky="w")

                # Score
                Label(entry_frame, text=score_text, font=self.style.get_font(14),
                    bg=self.style.GREEN_BG, fg=self.style.WHITE_TEXT).grid(row=0, column=2, sticky="e", padx=(100,0))
                entry_frame.columnconfigure(2, weight=1)
        else:
            self.create_arcade_label(leaderboard_frame, text="No scores yet!", font_size=16).grid(row=0, column=0,
                                                                                                pady=10)

        # Buttons
        button_frame = Frame(self.current_frame, bg=self.style.ARCADE_BG)
        button_frame.grid(row=2, column=0, pady=20)
        self.create_arcade_button(button_frame, text="BACK TO START", command=self.show_name_screen,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=0, column=0, padx=20)
        self.create_arcade_button(button_frame, text="CLEAR ALL", command=self.clear_all_scores,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=0, column=1, padx=20)
        self.create_arcade_button(button_frame, text="SAVE FILE", command=self.save_scores_to_csv,
                                color=self.style.GREEN_TEXT_DEEP).grid(row=0, column=2, padx=20, pady=10)

        self.current_frame.grid_columnconfigure(0, weight=1)
        leaderboard_frame.grid_columnconfigure(0, weight=1)
        leaderboard_container.grid_columnconfigure(0, weight=1)

    def clear_all_scores(self):
        """Clears all high scores and updates the display."""
        result = messagebox.askyesno("Clear All Scores", "Are you sure you want to clear all high scores? This cannot be undone.")
        if result:
            self.high_scores = []  # Clear the high scores list
            self._save_scores()  # Save the empty list to the file
            self.show_full_leaderboard()  # Refresh the leaderboard display

    def disable_widgets(self, widget, exclude_widget=None):
        """Recursively disable all child widgets except exclude_widget."""
        for child in widget.winfo_children():
            if child == exclude_widget:
                continue
            try:
                child.config(state=DISABLED)
            except:
                pass
            self.disable_widgets(child, exclude_widget)

    def enable_widgets(self, widget, exclude_widget=None):
        """Recursively enable all child widgets except exclude_widget."""
        for child in widget.winfo_children():
            if child == exclude_widget:
                continue
            try:
                child.config(state=NORMAL)
            except:
                pass
            self.enable_widgets(child, exclude_widget)

    def show_pause_popup(self):
        # Check if overlay already exists
        if hasattr(self, 'pause_window') and self.pause_window.winfo_exists():
            return  # Already shown

        self.pause_window = Toplevel(self.window)
        self.pause_window.title("Paused")
        self.pause_window.overrideredirect(True)

        # Get main window position and size
        self.window.update_idletasks()  # Make sure geometry info is current
        parent_x = self.window.winfo_rootx()
        parent_y = self.window.winfo_rooty()
        parent_width = self.window.winfo_width()
        parent_height = self.window.winfo_height()

        # Set overlay geometry to match main window
        self.pause_window.geometry(f"{parent_width}x{parent_height}+{parent_x}+{parent_y}")

        # Make overlay modal
        self.pause_window.transient(self.window)
        self.pause_window.grab_set()
        self.pause_window.lift()

        # Set background color
        self.pause_window.configure(bg=self.style.GREEN_ACCENT_DARK)

        # Create the content frame centered
        frame_size = min(parent_width, parent_height) * 0.6
        frame = Frame(self.pause_window, bg=self.style.GREEN_ACCENT_DARK, relief=RAISED, bd=4)
        frame.place(relx=0.5, rely=0.5, anchor=CENTER, width=frame_size, height=frame_size * 0.6)

        # "GAME PAUSED" Label
        Label(frame, text="GAME PAUSED", font=self.style.get_font(24, "bold"),
              bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT).pack(pady=20)

        # Volume slider
        volume_label = Label(frame, text="Volume", font=self.style.get_font(16),
                             bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT)
        volume_label.pack(pady=(10, 5))
        volume_scale = Scale(frame, from_=0, to=1, resolution=0.1, orient=HORIZONTAL,
                             bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT,
                             highlightbackground=self.style.GREEN_ACCENT_DARK,
                             command=self.set_volume)
        volume_scale.set(pygame.mixer.music.get_volume())
        volume_scale.pack(pady=5)

        # Buttons (Resume and Exit)
        buttons_frame = Frame(frame, bg=self.style.GREEN_ACCENT_DARK)
        buttons_frame.pack(pady=20)

        resume_btn = Button(buttons_frame, text="RESUME", font=self.style.get_font(16, "bold"),
                            bg=self.style.GREEN_ACCENT_LIGHT, fg=self.style.GREEN_TEXT_DEEP,
                            command=self.resume_game)
        exit_btn = Button(buttons_frame, text="EXIT GAME", font=self.style.get_font(16, "bold"),
                          bg="#CC5555", fg=self.style.WHITE_TEXT,
                          command=self._on_closing)
        resume_btn.pack(side=LEFT, padx=10)
        exit_btn.pack(side=LEFT, padx=10)

        # Optional: Bind the main window's move/resize to update overlay position
        def update_overlay_position(event=None):
            if hasattr(self, 'pause_window') and self.pause_window.winfo_exists():
                self.window.update_idletasks()
                x = self.window.winfo_rootx()
                y = self.window.winfo_rooty()
                width = self.window.winfo_width()
                height = self.window.winfo_height()
                self.pause_window.geometry(f"{width}x{height}+{x}+{y}")

        self.window.bind('<Configure>', update_overlay_position)

    def set_volume(self, val):
        # Set volume based on slider
        volume = float(val)
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(volume)

    def show_pause_overlay(self):
        if hasattr(self, 'pause_frame') and self.pause_frame.winfo_ismapped():
            return  # Already showing

        # Assuming self.current_frame or a specific container for game content
        self.pause_frame = Frame(self.current_frame, bg=self.style.GREEN_ACCENT_DARK)
        self.pause_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        Label(self.pause_frame, text="GAME PAUSED", font=self.style.get_font(24, "bold"),
              bg=self.style.GREEN_ACCENT_DARK, fg=self.style.WHITE_TEXT).pack(pady=20)

        # Add volume slider and buttons as needed
        # ...

    def hide_pause_overlay(self):
        if hasattr(self, 'pause_frame'):
            self.pause_frame.destroy()

    def resume_game(self):
        if hasattr(self, 'pause_window'):
            self.pause_window.destroy()
            del self.pause_window
        self.paused = False
        # Do NOT reset self.time_left here!
        # Instead, just restart the countdown with the remaining time
        self._start_timer()


    def toggle_pause(self):
        if hasattr(self, 'pause_window') and self.pause_window.winfo_exists():
            # Popup exists, so resume
            self.resume_game()
        else:
            # Show pause popup
            self.paused = True
            self._stop_timer()
            self.show_pause_popup()
    # --- Timer Methods ---

    def _start_timer(self):
        """Starts the countdown for the current question."""
        self._stop_timer()
        if not hasattr(self, 'time_left') or self.time_left <= 0:
            self.time_left = self.TIMER_DURATION
        # Only update if timer_label exists
        if hasattr(self, 'timer_label') and self.timer_label:
            self.timer_label.config(text=f"TIME: {self.time_left:02d}", fg=self.style.WHITE_TEXT)
        self.timer_job = self.window.after(1000, self._countdown)

    def _countdown(self):
        """Handles the second-by-second countdown."""
        if self.paused:
            return
        if not hasattr(self, 'timer_label') or not self.timer_label:
            return  # Exit if the label no longer exists
        if self.time_left > 0:
            self.time_left -= 1
            color = "#FF3333" if self.time_left <= 5 else self.style.WHITE_TEXT
            self.timer_label.config(text=f"TIME: {self.time_left:02d}", fg=color)
            self.timer_job = self.window.after(1000, self._countdown)
        else:
            # Time's up code...
            self._stop_timer()
            # ...



    def record_player_score(self):
        filename = "players_scores.csv"
        file_exists = os.path.isfile(filename)
        # Append mode
        with open(filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists:
                # Write header if file does not exist
                writer.writerow(["Name", "Score", "Total Questions"])
            writer.writerow([self.username, self.score, self.total_questions])

    def save_scores_to_csv(self):
        filename = "players_highscores.csv"
        # Prepare data
        with open(filename, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=["Name", "Score", "Total"])
            writer.writeheader()
            for record in self.high_scores:
                writer.writerow({
                    "Name": record.get("name", "N/A"),
                    "Score": record.get("score", 0),
                    "Total": record.get("total", self.total_questions)
                })
        messagebox.showinfo("Save Successful", f"High scores exported to {filename}")



if __name__ == "__main__":
    try:
        # Initialize Pygame before running the Quiz
        if 'pygame' not in sys.modules:
            import pygame

        if not pygame.get_init():
            pygame.init()

        Quiz()
    except NameError:
        messagebox.showerror("Initialization Error",
                             "Please ensure 'from data import questions' successfully loads a list named 'questions' before running.")
    except Exception as e:
        # This catches any other unexpected error on startup
        messagebox.showerror("Runtime Error", f"An unexpected error occurred: {e}")
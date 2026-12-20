import tkinter as tk
import random
import os

try:
    import winsound
    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False


class GameMode:
    def __init__(self, name):
        self.name = name

    def generate_question(self):
        raise NotImplementedError


class AddMode(GameMode):
    def __init__(self):
        super().__init__("EASY (+ ADD)")

    def generate_question(self):
        num1 = random.randint(1, 5)
        num2 = random.randint(1, 5)
        return num1, num2, "+", num1 + num2


class SubMode(GameMode):
    def __init__(self):
        super().__init__("MEDIUM (- SUB)")

    def generate_question(self):
        num1 = random.randint(2, 5)
        num2 = random.randint(1, num1 - 1)
        return num1, num2, "-", num1 - num2


class HardMode(GameMode):
    def __init__(self):
        super().__init__("HARD (MIXED)")

    def generate_question(self):
        if random.randint(1, 2) == 1:
            num1 = random.randint(3, 5)
            num2 = random.randint(3, 5)
            return num1, num2, "+", num1 + num2
        else:
            num1 = random.randint(4, 5)
            num2 = random.randint(1, num1 - 1)
            return num1, num2, "-", num1 - num2


class FruitMathGame:
    FRUITS = ["🍎", "🍊", "🍓", "🍇", "🍌", "🍉"]

    def __init__(self, root):
        self.root = root
        self.root.title("Fruit Math!")
        self.root.geometry("820x580")
        self.root.resizable(False, False)
        self.root.configure(bg="#1E293B")

        self.__score = 0
        self.__lives = 3
        self.__is_paused = False
        self.__sound_on = True
        self.mode = None
        self.correct_answer = 0
        self.current_question = None

        self.container = tk.Frame(self.root, bg="#1E293B")
        self.container.pack(fill="both", expand=True)

        self.pause_overlay = None
        self.show_start_screen()

    def get_score(self):
        return self.__score

    def get_lives(self):
        return self.__lives

    def play_tone(self, kind):
        if not self.__sound_on or not HAS_SOUND:
            return
        files = {
            "correct": "win.wav",
            "wrong": "wrong.wav",
            "win": "cheer.wav",
            "lose": "lose.wav",
        }
        filename = files.get(kind)
        if not filename:
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        if os.path.exists(path):
            try:
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            except Exception:
                pass

    def toggle_sound(self, btn=None):
        self.__sound_on = not self.__sound_on
        if btn is not None:
            btn.config(
                text="🔊 SOUND ON" if self.__sound_on else "🔇 MUTE",
                bg="#10B981" if self.__sound_on else "#64748B"
            )

    def clear_screen(self):
        if self.pause_overlay is not None:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_start_screen(self):
        self.clear_screen()
        self.__is_paused = False
        self.container.configure(bg="#0F172A")

        top_bar = tk.Frame(self.container, bg="#0F172A")
        top_bar.pack(fill="x", padx=20, pady=15)

        sound_btn = tk.Button(
            top_bar,
            text="🔊 SOUND ON" if self.__sound_on else "🔇 MUTE",
            font=("Segoe UI", 11, "bold"),
            bg="#10B981" if self.__sound_on else "#64748B",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2"
        )
        sound_btn.config(command=lambda: self.toggle_sound(sound_btn))
        sound_btn.pack(side="right")

        title = tk.Label(
            self.container,
            text="🍎 FRUIT MATH! 🍊",
            font=("Segoe UI", 42, "bold"),
            fg="#F59E0B",
            bg="#0F172A"
        )
        title.pack(pady=(55, 10))

        subtitle = tk.Label(
            self.container,
            text="Choose a mode to start playing!",
            font=("Segoe UI", 16),
            fg="#CBD5E1",
            bg="#0F172A"
        )
        subtitle.pack(pady=(0, 45))

        btn_frame = tk.Frame(self.container, bg="#0F172A")
        btn_frame.pack()

        modes = [
            ("+ ADD\n(Easy)", "#10B981", "#059669", AddMode),
            ("- SUB\n(Medium)", "#3B82F6", "#2563EB", SubMode),
            ("HARD\n(Mixed)", "#EF4444", "#DC2626", HardMode),
        ]

        for label, color, active_color, mode_cls in modes:
            btn = tk.Button(
                btn_frame,
                text=label,
                font=("Segoe UI", 18, "bold"),
                bg=color,
                fg="white",
                activebackground=active_color,
                activeforeground="white",
                width=11,
                height=3,
                bd=0,
                cursor="hand2",
                command=lambda cls=mode_cls: self.start_game(cls())
            )
            btn.pack(side="left", padx=18)

        footer = tk.Label(
            self.container,
            text="Reach 10/10 to win  •  3 Hearts",
            font=("Segoe UI", 12),
            fg="#94A3B8",
            bg="#0F172A"
        )
        footer.pack(side="bottom", pady=28)

    def start_game(self, mode):
        self.mode = mode
        self.__score = 0
        self.__lives = 3
        self.__is_paused = False
        self.build_game_screen()
        self.next_question()

    def build_game_screen(self):
        self.clear_screen()
        self.container.configure(bg="#F8FAFC")

        hud = tk.Frame(self.container, bg="#1E293B", height=70)
        hud.pack(fill="x")
        hud.pack_propagate(False)

        self.score_label = tk.Label(
            hud,
            text="⭐ 0 / 10",
            font=("Segoe UI", 18, "bold"),
            fg="#F59E0B",
            bg="#1E293B"
        )
        self.score_label.pack(side="left", padx=25)

        self.mode_label = tk.Label(
            hud,
            text=self.mode.name,
            font=("Segoe UI", 13, "bold"),
            fg="#CBD5E1",
            bg="#1E293B"
        )
        self.mode_label.pack(side="left", padx=20)

        pause_btn = tk.Button(
            hud,
            text="⏸ PAUSE",
            font=("Segoe UI", 12, "bold"),
            bg="#F59E0B",
            fg="#0F172A",
            activebackground="#D97706",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.open_pause_menu
        )
        pause_btn.pack(side="right", padx=20)

        self.hearts_label = tk.Label(
            hud,
            text="❤️ ❤️ ❤️",
            font=("Segoe UI", 20),
            fg="#EF4444",
            bg="#1E293B"
        )
        self.hearts_label.pack(side="right", padx=15)

        self.feedback_label = tk.Label(
            self.container,
            text="",
            font=("Segoe UI", 16, "bold"),
            bg="#F8FAFC",
            fg="#10B981"
        )
        self.feedback_label.pack(pady=(18, 5))

        question_card = tk.Frame(
            self.container,
            bg="white",
            highlightbackground="#CBD5E1",
            highlightthickness=2
        )
        question_card.pack(padx=40, pady=10, fill="both", expand=True)

        self.question_frame = tk.Frame(question_card, bg="white")
        self.question_frame.place(relx=0.5, rely=0.5, anchor="center")

        self.left_fruits_label = tk.Label(
            self.question_frame,
            text="",
            font=("Segoe UI Emoji", 34),
            bg="white",
            fg="#0F172A",
            wraplength=250,
            justify="center"
        )
        self.left_fruits_label.pack(side="left", padx=18)

        self.op_label = tk.Label(
            self.question_frame,
            text="+",
            font=("Segoe UI", 48, "bold"),
            bg="white",
            fg="#1E293B"
        )
        self.op_label.pack(side="left", padx=18)

        self.right_fruits_label = tk.Label(
            self.question_frame,
            text="",
            font=("Segoe UI Emoji", 34),
            bg="white",
            fg="#0F172A",
            wraplength=250,
            justify="center"
        )
        self.right_fruits_label.pack(side="left", padx=18)

        self.buttons_frame = tk.Frame(self.container, bg="#F8FAFC")
        self.buttons_frame.pack(pady=(15, 30))

        self.answer_buttons = []
        for _ in range(3):
            btn = tk.Button(
                self.buttons_frame,
                text="",
                font=("Segoe UI", 24, "bold"),
                bg="#3B82F6",
                fg="white",
                activebackground="#2563EB",
                activeforeground="white",
                width=6,
                height=1,
                bd=0,
                cursor="hand2"
            )
            btn.pack(side="left", padx=22)
            self.answer_buttons.append(btn)

    def update_hud(self):
        self.score_label.config(text=f"⭐ {self.__score} / 10")
        hearts = " ".join(["❤️"] * self.__lives + ["🤍"] * (3 - self.__lives))
        self.hearts_label.config(text=hearts)

    def next_question(self):
        self.update_hud()
        if self.__score >= 10:
            self.show_end_screen(won=True)
            return

        num1, num2, op, correct = self.mode.generate_question()
        self.correct_answer = correct
        fruit = random.choice(self.FRUITS)

        self.left_fruits_label.config(text=" ".join([fruit] * num1))
        self.op_label.config(text=op)
        self.right_fruits_label.config(text=" ".join([fruit] * num2))
        self.feedback_label.config(text="")

        correct_slot = random.randint(0, 2)
        options = [
            correct if correct_slot == 0 else correct + 1,
            correct if correct_slot == 1 else correct + 2,
            correct if correct_slot == 2 else correct + 3,
        ]

        for i, btn in enumerate(self.answer_buttons):
            val = options[i]
            btn.config(text=str(val), command=lambda v=val: self.check_answer(v))

    def check_answer(self, chosen):
        if self.__is_paused:
            return

        if chosen == self.correct_answer:
            self.__score += 1
            self.play_tone("correct")
            self.feedback_label.config(text="Great! +1", fg="#10B981")
            self.update_hud()
            self.root.after(350, self.next_question)
        else:
            self.__lives -= 1
            self.play_tone("wrong")
            self.feedback_label.config(text="Try again! -1 ❤️", fg="#EF4444")
            self.update_hud()
            if self.__lives <= 0:
                self.root.after(350, lambda: self.show_end_screen(won=False))

    def open_pause_menu(self):
        if self.__is_paused:
            return
        self.__is_paused = True

        self.pause_overlay = tk.Frame(self.root, bg="#0F172A")
        self.pause_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        card = tk.Frame(
            self.pause_overlay,
            bg="#1E293B",
            highlightbackground="#F59E0B",
            highlightthickness=3,
            padx=50,
            pady=40
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="PAUSED",
            font=("Segoe UI", 36, "bold"),
            fg="#F59E0B",
            bg="#1E293B"
        ).pack(pady=(0, 30))

        tk.Button(
            card,
            text="▶ RESUME",
            font=("Segoe UI", 16, "bold"),
            bg="#10B981",
            fg="white",
            activebackground="#059669",
            width=16,
            pady=10,
            bd=0,
            cursor="hand2",
            command=self.close_pause_menu
        ).pack(pady=10)

        tk.Button(
            card,
            text="🏠 MAIN MENU",
            font=("Segoe UI", 16, "bold"),
            bg="#EF4444",
            fg="white",
            activebackground="#DC2626",
            width=16,
            pady=10,
            bd=0,
            cursor="hand2",
            command=self.show_start_screen
        ).pack(pady=10)

    def close_pause_menu(self):
        self.__is_paused = False
        if self.pause_overlay is not None:
            self.pause_overlay.destroy()
            self.pause_overlay = None

    def show_end_screen(self, won):
        self.clear_screen()
        bg_color = "#064E3B" if won else "#450A0A"
        self.container.configure(bg=bg_color)
        self.play_tone("win" if won else "lose")

        title_text = "🏆 YOU WIN! 🏆" if won else "💔 GAME OVER 💔"
        sub_text = (
            f"Awesome job! Final Score: {self.__score}/10"
            if won else
            f"Out of hearts! Final Score: {self.__score}/10"
        )

        tk.Label(
            self.container,
            text=title_text,
            font=("Segoe UI", 44, "bold"),
            fg="#F59E0B" if won else "#FCA5A5",
            bg=bg_color
        ).pack(pady=(150, 15))

        tk.Label(
            self.container,
            text=sub_text,
            font=("Segoe UI", 18),
            fg="white",
            bg=bg_color
        ).pack(pady=(0, 45))

        tk.Button(
            self.container,
            text="PLAY AGAIN",
            font=("Segoe UI", 18, "bold"),
            bg="#F59E0B",
            fg="#0F172A",
            activebackground="#D97706",
            width=16,
            pady=12,
            bd=0,
            cursor="hand2",
            command=self.show_start_screen
        ).pack()


if __name__ == "__main__":
    root = tk.Tk()
    app = FruitMathGame(root)
    root.mainloop()

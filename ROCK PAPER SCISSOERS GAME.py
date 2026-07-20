import random
import tkinter as tk
from tkinter import messagebox

CHOICE_NAMES = {'R': 'Rock', 'P': 'Paper', 'S': 'Scissors'}
WEAPON_SYMBOLS = {'R': '🪨', 'P': '📄', 'S': '✂️'}
COUNTER = {'R': 'P', 'P': 'S', 'S': 'R'}


def get_computer_choice(last_human_choice=None, difficulty='Normal'):
    return COUNTER[last_human_choice] if difficulty == 'Smart' and last_human_choice else random.choice(list(CHOICE_NAMES))


def multi_determine_winner(choices):
    if not choices:
        return [], "No choices made."

    normalized_choices = {player: choice.upper() for player, choice in choices.items()}
    unique_choices = set(normalized_choices.values())

    if len(unique_choices) == 1:
        return [], "It's a tie! Everyone picked the same weapon."

    beats = {'R': 'S', 'P': 'R', 'S': 'P'}
    winning_choices = [choice for choice in unique_choices if all(beats[choice] == other for other in unique_choices if other != choice)]

    if len(winning_choices) != 1:
        return [], "It's a tie! No single weapon beats all others."

    winning_choice = winning_choices[0]
    winners = [player for player, choice in normalized_choices.items() if choice == winning_choice]
    return winners, f"Winner(s): {', '.join(winners)} ({WEAPON_SYMBOLS[winning_choice]})"


class RockPaperScissorsGUI:
    def __init__(self, master):
        self.master = master
        master.title("Rock, Paper, Scissors!")
        master.configure(bg="#fff4b3")

        self.label = tk.Label(master, text="Welcome to GUI Rock, Paper, Scissors!", bg="#fff4b3", fg="#7a2e8a", font=("Arial", 12, "bold"))
        self.label.pack()

        self.setup_frame = tk.Frame(master, bg="#fff4b3")
        self.setup_frame.pack()

        for text, var, width in [("Human Players:", None, 5), ("Computer Players:", None, 5)]:
            label = tk.Label(self.setup_frame, text=text, bg="#fff4b3", fg="#2d6a4f")
            label.pack(side=tk.LEFT)
            entry = tk.Entry(self.setup_frame, width=width)
            entry.pack(side=tk.LEFT)
            entry.insert(0, "1")
            setattr(self, text.lower().replace(" ", "_")[:-1] + "_entry", entry)

        self.difficulty_var = tk.StringVar(value="Normal")
        tk.Label(self.setup_frame, text="Difficulty:", bg="#fff4b3", fg="#2d6a4f").pack(side=tk.LEFT, padx=(10, 0))
        tk.OptionMenu(self.setup_frame, self.difficulty_var, "Normal", "Smart").pack(side=tk.LEFT)

        self.round_limit_entry = tk.Entry(self.setup_frame, width=5)
        self.round_limit_entry.pack(side=tk.LEFT, padx=(10, 0))
        self.round_limit_entry.insert(0, "5")

        self.start_button = tk.Button(master, text="Start Game", command=self.start_game, bg="#7dd3fc", fg="#0f172a", font=("Arial", 10, "bold"))
        self.start_button.pack()

        self.game_frame = tk.Frame(master, bg="#fdf2f8")
        self.game_frame.pack()
        self.game_frame.config(pady=10)

        self.player_choices_label = tk.Label(self.game_frame, text="", bg="#fdf2f8", fg="#1d4ed8")
        self.player_choices_label.pack()
        self.result_label = tk.Label(self.game_frame, text="", bg="#fdf2f8", fg="#b45309")
        self.result_label.pack()
        self.score_label = tk.Label(self.game_frame, text="", bg="#fdf2f8", fg="#0f766e")
        self.score_label.pack()
        self.history_label = tk.Label(self.game_frame, text="", bg="#fdf2f8", fg="#7c3aed")
        self.history_label.pack(pady=(5, 0))
        self.play_again_button = tk.Button(self.game_frame, text="Play Again", command=self.restart_game, bg="#f9a8d4", fg="#111827", font=("Arial", 10, "bold"))
        self.play_again_button.pack(pady=(5, 0))

        self.choice_buttons_frame = tk.Frame(self.game_frame, bg="#fdf2f8")
        self.choice_buttons_frame.pack()
        self.choice_buttons = {}
        for code, symbol, color in [('R', '🪨', '#fde68a'), ('P', '📄', '#bfdbfe'), ('S', '✂️', '#fecaca')]:
            self.choice_buttons[code] = tk.Button(self.choice_buttons_frame, text=symbol, command=lambda c=code: self.make_choice(c), bg=color, fg="#111827", font=("Arial", 12, "bold"), width=4)
            self.choice_buttons[code].pack(side=tk.LEFT)

        self.quit_button = tk.Button(master, text="Quit Game", command=master.quit, bg="#f87171", fg="#ffffff", font=("Arial", 10, "bold"))
        self.quit_button.pack()
        self.game_frame.pack_forget()
        self.quit_button.pack_forget()

        self.players = []
        self.scores = {}
        self.round_number = self.round_limit = 0
        self.current_human_player_index = 0
        self.all_players_choices = {}
        self.game_history = []
        self.last_human_choice = None
        self.difficulty = 'Normal'

    def reset_game_state(self):
        self.scores = {player: 0 for player in self.players}
        self.round_number = self.current_human_player_index = 0
        self.all_players_choices = {}
        self.game_history = []
        self.last_human_choice = None
        self.history_label.config(text="Round History:\nNo rounds yet.")

    def start_game(self):
        try:
            num_human = int(self.human_players_entry.get())
            num_computer = int(self.computer_players_entry.get())

            if num_human < 1 or num_computer < 0:
                messagebox.showerror("Invalid Input", "Human players must be 1 or more, computer players 0 or more.")
                return

            try:
                self.round_limit = max(1, int(self.round_limit_entry.get()))
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid round limit.")
                return

            self.difficulty = self.difficulty_var.get()
            self.players = [f"Player {i + 1}" for i in range(num_human)] + [f"Computer {i + 1}" for i in range(num_computer)]
            self.reset_game_state()

            self.setup_frame.pack_forget()
            self.start_button.pack_forget()
            self.label.config(text=f"Game starting with {num_human} human(s) and {num_computer} computer(s).")
            self.game_frame.pack()
            self.quit_button.pack()

            self.play_round()

        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers for players.")

    def restart_game(self):
        self.reset_game_state()
        self.play_round()

    def play_round(self):
        self.round_number += 1
        self.label.config(text=f"--- Round {self.round_number} ---")
        self.player_choices_label.config(text="")
        self.result_label.config(text="")
        self.display_current_scores()
        self.all_players_choices = {player: get_computer_choice(self.last_human_choice, self.difficulty) for player in self.players if player.startswith('Computer')}
        self.ask_human_choice()

    def get_human_players(self):
        return [player for player in self.players if player.startswith('Player')]

    def set_choice_buttons_state(self, state):
        for button in self.choice_buttons.values():
            button.config(state=state)

    def ask_human_choice(self):
        human_players = self.get_human_players()
        if self.current_human_player_index < len(human_players):
            current_player = human_players[self.current_human_player_index]
            self.label.config(text=f"{current_player}, choose your weapon:")
            self.set_choice_buttons_state(tk.NORMAL)
        else:
            self.process_round_choices()

    def make_choice(self, choice):
        human_players = self.get_human_players()
        if self.current_human_player_index >= len(human_players):
            return

        current_player = human_players[self.current_human_player_index]
        self.all_players_choices[current_player] = choice
        self.last_human_choice = choice
        self.set_choice_buttons_state(tk.DISABLED)

        self.current_human_player_index += 1
        self.ask_human_choice()

    def process_round_choices(self):
        choices_text = "\n--- Round Choices ---\n"
        for player, choice in self.all_players_choices.items():
            choices_text += f"{player} chose: {WEAPON_SYMBOLS[choice]} ({CHOICE_NAMES[choice]})\n"
        self.player_choices_label.config(text=choices_text)

        winners_of_round, result_message = multi_determine_winner(self.all_players_choices)
        self.result_label.config(text=result_message)
        if winners_of_round:
            for winner in winners_of_round:
                self.scores[winner] += 1

        self.display_current_scores()
        self.game_history.append(result_message)
        self.history_label.config(text="Round History:\n" + "\n".join(f"- {e}" for e in self.game_history[-5:]))

        self.current_human_player_index = 0
        if self.round_number >= self.round_limit:
            self.label.config(text="Game Over!")
            self.result_label.config(text=self.result_label.cget("text") + "\n\nFinal Score")
            self.display_current_scores()
            messagebox.showinfo("Game Over", "\n".join(f"{player}: {score}" for player, score in self.scores.items()))
        else:
            self.master.after(2000, self.play_round)

    def display_current_scores(self):
        score_text = "Current Scores:\n"
        for player, score in self.scores.items():
            score_text += f" {player}: {score}\n"
        self.score_label.config(text=score_text)
if __name__ == "__main__":
    root = tk.Tk()
    my_gui = RockPaperScissorsGUI(root)
    root.mainloop()

import os
import json
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.core.audio import SoundLoader

Window.clearcolor = (0.025, 0.04, 0.085, 1)


# ---------------- COLORS ----------------

BG = (0.025, 0.04, 0.085, 1)
PANEL = (0.055, 0.085, 0.15, 1)
CYAN = (0.0, 0.75, 1, 1)
PURPLE = (0.43, 0.22, 0.85, 1)
GREEN = (0.05, 0.68, 0.43, 1)
WHITE = (0.94, 0.97, 1, 1)
MUTED = (0.55, 0.65, 0.8, 1)


# ---------------- UI COMPONENTS ----------------

class Panel(BoxLayout):
    def __init__(self, color=PANEL, radius=18, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            self.bg_color = Color(*color)
            self.bg_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(radius)]
            )

        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size


class GameButton(Button):
    def __init__(
        self,
        text="",
        color=CYAN,
        text_color=WHITE,
        radius=14,
        **kwargs
    ):
        super().__init__(**kwargs)

        self.text = text
        self.color = text_color
        self.font_size = "16sp"
        self.bold = True
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)

        with self.canvas.before:
            self.bg_color = Color(*color)
            self.bg_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(radius)]
            )

        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size


def label(text, size=16, color=WHITE, bold=False):
    return Label(
        text=text,
        font_size=f"{size}sp",
        color=color,
        bold=bold,
        halign="center",
        valign="middle"
    )


# ---------------- MAIN MENU ----------------

class MenuScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        scroll = ScrollView()
        content = BoxLayout(
            orientation="vertical",
            spacing=dp(13),
            size_hint_y=None,
            padding=[0, dp(5)]
        )
        content.bind(minimum_height=content.setter("height"))

        # Logo
        logo = label(
            "[b]GHANI[/b] [color=00C8FF]PUZZLE[/color]",
            27, WHITE, True
        )
        logo.markup = True
        logo.size_hint_y = None
        logo.height = dp(55)
        content.add_widget(logo)

        subtitle = label(
            "MASTER PRO  •  BRAIN CHALLENGE",
            11, MUTED, True
        )
        subtitle.size_hint_y = None
        subtitle.height = dp(25)
        content.add_widget(subtitle)

        # Profile
        profile = Panel(
            orientation="horizontal",
            padding=dp(14),
            spacing=dp(10),
            size_hint_y=None,
            height=dp(90)
        )

        profile.add_widget(label("👑", 35))

        player_box = BoxLayout(orientation="vertical")

        player_box.add_widget(label(
            "WELCOME BACK", 11, MUTED, True
        ))

        self.player_label = label(
            "PUZZLE PLAYER", 19, WHITE, True
        )
        player_box.add_widget(self.player_label)

        profile.add_widget(player_box)

        self.coins = label(
            "🪙 0", 18, (1, 0.78, 0.15, 1), True
        )
        profile.add_widget(self.coins)

        content.add_widget(profile)

        # Statistics
        content.add_widget(label(
            "YOUR GAME STATISTICS", 15, CYAN, True
        ))

        stats = GridLayout(
            cols=3,
            spacing=dp(8),
            size_hint_y=None,
            height=dp(80)
        )

        self.best = label("0\nBEST SCORE", 13, WHITE, True)
        self.wins = label("0\nWINS", 13, WHITE, True)
        self.levels = label("1\nLEVELS", 13, WHITE, True)

        for item in (self.best, self.wins, self.levels):
            card = Panel(
                padding=dp(5),
                radius=13
            )
            card.add_widget(item)
            stats.add_widget(card)

        content.add_widget(stats)

        # Play section
        content.add_widget(label(
            "SELECT YOUR CHALLENGE", 18, WHITE, True
        ))

        content.add_widget(label(
            "Choose your difficulty and test your brain",
            12, MUTED
        ))

        modes = [
            ("🟢 EASY", "3 x 3", 3, GREEN),
            ("🔵 MEDIUM", "4 x 4", 4, (0.05, 0.4, 0.8, 1)),
            ("🟣 HARD", "5 x 5", 5, PURPLE)
        ]

        for title, sub, number, color in modes:
            btn = GameButton(
                text=f"{title}       {sub}       ▶",
                color=color,
                size_hint_y=None,
                height=dp(65)
            )
            btn.bind(
                on_release=lambda instance, n=number:
                self.play(n)
            )
            content.add_widget(btn)

        # Extra buttons
        board_btn = GameButton(
            text="🏆  LEADERBOARD",
            color=(0.65, 0.35, 0.08, 1),
            size_hint_y=None,
            height=dp(55)
        )
        board_btn.bind(on_release=self.open_board)
        content.add_widget(board_btn)

        sound_btn = GameButton(
            text="🔊  SOUND SETTINGS",
            color=(0.17, 0.23, 0.39, 1),
            size_hint_y=None,
            height=dp(50)
        )
        sound_btn.bind(on_release=self.sound)
        content.add_widget(sound_btn)

        content.add_widget(label(
            "GHANI PUZZLE MASTER PRO",
            11, MUTED, True
        ))

        scroll.add_widget(content)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        app = App.get_running_app()
        data = app.data

        self.coins.text = f"🪙 {data['coins']}"
        self.wins.text = f"{data['wins']}\nWINS"
        self.best.text = f"{data['best']}\nBEST SCORE"
        self.levels.text = (
            f"{len(data['unlocked'])}\nLEVELS"
        )

        self.player_label.text = app.player_name.upper()

    def play(self, number):
        app = App.get_running_app()
        app.start_level(number)

    def open_board(self, *args):
        self.manager.current = "leaderboard"

    def sound(self, *args):
        app = App.get_running_app()
        app.sound_enabled = not app.sound_enabled
        app.update_music()


# ---------------- GAME SCREEN ----------------

class GameScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.size_num = 3
        self.tiles = []
        self.moves = 0
        self.seconds = 0
        self.started = False
        self.finished = False
        self.timer = None

        root = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(9)
        )

        # Header
        header = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )

        back = GameButton(
            text="‹ HOME",
            color=(0.15, 0.2, 0.33, 1)
        )
        back.bind(on_release=self.go_home)

        header.add_widget(back)
        header.add_widget(label(
            "PUZZLE ARENA", 19, CYAN, True
        ))

        root.add_widget(header)

        # Score cards
        stats = GridLayout(
            cols=3,
            spacing=dp(8),
            size_hint_y=None,
            height=dp(72)
        )

        self.move_label = label(
            "0\nMOVES", 14, WHITE, True
        )
        self.time_label = label(
            "00:00\nTIME", 14, CYAN, True
        )
        self.score_label = label(
            "0\nSCORE", 14, WHITE, True
        )

        for item in (
            self.move_label,
            self.time_label,
            self.score_label
        ):
            card = Panel(
                padding=dp(5),
                radius=13
            )
            card.add_widget(item)
            stats.add_widget(card)

        root.add_widget(stats)

        # Level heading
        self.level_label = label(
            "LEVEL 1  •  EASY", 18, WHITE, True
        )
        self.level_label.size_hint_y = None
        self.level_label.height = dp(38)

        root.add_widget(self.level_label)

        # Board
        self.board_panel = Panel(
            padding=dp(7),
            radius=17
        )

        self.board = GridLayout(
            cols=3,
            spacing=dp(5)
        )

        self.board_panel.add_widget(self.board)
        root.add_widget(self.board_panel)

        # Message
        self.message = label(
            "Arrange numbers in correct order!",
            14, MUTED
        )
        self.message.size_hint_y = None
        self.message.height = dp(42)
        root.add_widget(self.message)

        # Buttons
        row = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        restart = GameButton(
            text="↻ RESTART",
            color=(0.04, 0.58, 0.88, 1)
        )
        restart.bind(on_release=self.restart)

        hint = GameButton(
            text="💡 HINT",
            color=(0.04, 0.58, 0.35, 1)
        )
        hint.bind(on_release=self.hint)

        row.add_widget(restart)
        row.add_widget(hint)

        root.add_widget(row)

        self.next_button = GameButton(
            text="NEXT LEVEL  ➜",
            color=GREEN,
            size_hint_y=None,
            height=dp(48)
        )
        self.next_button.disabled = True
        self.next_button.opacity = 0.45
        self.next_button.bind(on_release=self.next_level)

        root.add_widget(self.next_button)

        self.add_widget(root)

    def solved(self):
        return list(range(1, self.size_num ** 2)) + [0]

    def neighbors(self, index):
        r, c = divmod(index, self.size_num)
        result = []

        if r > 0:
            result.append(index - self.size_num)
        if r < self.size_num - 1:
            result.append(index + self.size_num)
        if c > 0:
            result.append(index - 1)
        if c < self.size_num - 1:
            result.append(index + 1)

        return result

    def start_level(self, number):
        if self.timer:
            self.timer.cancel()
            self.timer = None

        self.size_num = number
        self.moves = 0
        self.seconds = 0
        self.started = False
        self.finished = False

        self.tiles = self.solved()

        # Solvable shuffle
        for _ in range(120 * number):
            empty = self.tiles.index(0)
            target = random.choice(self.neighbors(empty))

            self.tiles[empty], self.tiles[target] = (
                self.tiles[target], self.tiles[empty]
            )

        names = {3: "EASY", 4: "MEDIUM", 5: "HARD"}

        self.level_label.text = (
            f"LEVEL {number-2}  •  {names[number]}"
        )

        self.message.text = "Arrange all numbers in order!"
        self.next_button.disabled = True
        self.next_button.opacity = 0.45

        self.update_stats()
        self.draw()
        self.manager.current = "game"

    def draw(self):
        self.board.clear_widgets()
        self.board.cols = self.size_num

        for i, number in enumerate(self.tiles):

            if number == 0:
                btn = GameButton(
                    text="",
                    color=(0.035, 0.055, 0.10, 1),
                    radius=11
                )
                btn.disabled = True

            else:
                btn = GameButton(
                    text=str(number),
                    color=(0.04, 0.40, 0.75, 1),
                    radius=11
                )

                btn.font_size = (
                    "29sp" if self.size_num == 3
                    else "23sp" if self.size_num == 4
                    else "19sp"
                )

                btn.bind(
                    on_release=lambda instance, idx=i:
                    self.move(idx)
                )

            self.board.add_widget(btn)

            btn.opacity = 0.65
            Animation(
                opacity=1,
                duration=0.15
            ).start(btn)

    def move(self, index):
        if self.finished:
            return

        empty = self.tiles.index(0)

        if index not in self.neighbors(empty):
            return

        if not self.started:
            self.started = True
            self.timer = Clock.schedule_interval(
                self.tick, 1
            )

        self.tiles[index], self.tiles[empty] = (
            self.tiles[empty], self.tiles[index]
        )

        self.moves += 1

        app = App.get_running_app()
        app.play_sound("move.wav")

        self.update_stats()
        self.draw()
        self.check_win()

    def tick(self, dt):
        if self.finished:
            return False

        self.seconds += 1
        self.update_stats()

    def update_stats(self):
        m = self.seconds // 60
        s = self.seconds % 60

        self.move_label.text = (
            f"{self.moves}\nMOVES"
        )

        self.time_label.text = (
            f"{m:02d}:{s:02d}\nTIME"
        )

        score = max(
            1000 - self.moves * 10 - self.seconds * 2,
            100
        )

        self.score_label.text = (
            f"{score}\nSCORE"
        )

    def hint(self, *args):
        if self.finished:
            return

        empty = self.tiles.index(0)
        options = self.neighbors(empty)

        def distance(i):
            num = self.tiles[i]
            target = num - 1

            r1, c1 = divmod(i, self.size_num)
            r2, c2 = divmod(target, self.size_num)

            return abs(r1-r2) + abs(c1-c2)

        best = min(options, key=distance)

        self.message.text = (
            f"💡 Try moving tile {self.tiles[best]}"
        )

    def restart(self, *args):
        self.start_level(self.size_num)

    def check_win(self):
        if self.tiles == self.solved():

            self.finished = True

            if self.timer:
                self.timer.cancel()
                self.timer = None

            score = max(
                1000 - self.moves * 10 - self.seconds * 2,
                100
            )

            app = App.get_running_app()
            app.play_sound("win.wav")

            app.complete_level(
                self.size_num,
                score,
                self.moves,
                self.seconds
            )

            self.message.text = (
                f"🏆 LEVEL COMPLETED!  SCORE: {score}"
            )

            self.next_button.disabled = False
            self.next_button.opacity = 1

            Animation(
                background_color=GREEN,
                duration=0.3
            ).start(self.next_button)

    def next_level(self, *args):
        if not self.finished:
            return

        if self.size_num < 5:
            self.start_level(self.size_num + 1)
        else:
            self.message.text = (
                "🎉 ALL CHALLENGES COMPLETED!"
            )
            self.next_button.disabled = True

    def go_home(self, *args):
        if self.timer:
            self.timer.cancel()
            self.timer = None

        self.manager.current = "menu"


# ---------------- LEADERBOARD ----------------

class LeaderboardScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        root.add_widget(label(
            "🏆 LEADERBOARD", 26, CYAN, True
        ))

        root.add_widget(label(
            "YOUR BEST GAME RECORDS", 12, MUTED
        ))

        self.records = label("", 16, WHITE)
        root.add_widget(self.records)

        back = GameButton(
            text="‹ BACK TO HOME",
            color=PURPLE,
            size_hint_y=None,
            height=dp(55)
        )

        back.bind(
            on_release=lambda x:
            setattr(self.manager, "current", "menu")
        )

        root.add_widget(back)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        app = App.get_running_app()
        records = app.data["leaderboard"]

        if not records:
            self.records.text = (
                "No records yet!\n\n"
                "Play your first game!"
            )
            return

        result = ""

        for i, item in enumerate(records[:10], 1):
            result += (
                f"#{i}   {item['name']}\n"
                f"       SCORE: {item['score']}\n\n"
            )

        self.records.text = result


# ---------------- MAIN APP ----------------

class GhaniPuzzleApp(App):

    def build(self):

        self.player_name = "Player"
        self.sound_enabled = True
        self.sounds = {}
        self.music = None

        self.data = {
            "coins": 0,
            "wins": 0,
            "best": 0,
            "unlocked": [3],
            "leaderboard": []
        }

        self.load_data()
        self.load_sounds()

        manager = ScreenManager()

        manager.add_widget(
            MenuScreen(name="menu")
        )

        self.game_screen = GameScreen(name="game")
        manager.add_widget(self.game_screen)

        manager.add_widget(
            LeaderboardScreen(name="leaderboard")
        )

        self.root = manager
        self.update_music()

        return manager

    def load_data(self):
        path = os.path.join(
            self.user_data_dir,
            "game_data.json"
        )

        try:
            with open(path, "r") as f:
                saved = json.load(f)
                self.data.update(saved)
        except:
            pass

    def save_data(self):
        path = os.path.join(
            self.user_data_dir,
            "game_data.json"
        )

        with open(path, "w") as f:
            json.dump(self.data, f)

    def load_sounds(self):
        folder = os.path.dirname(
            os.path.abspath(__file__)
        )

        for name in (
            "move.wav",
            "win.wav",
            "music.mp3"
        ):
            path = os.path.join(folder, name)

            if os.path.exists(path):
                sound = SoundLoader.load(path)

                if sound:
                    self.sounds[name] = sound

        self.music = self.sounds.get("music.mp3")

        if self.music:
            self.music.loop = True
            self.music.volume = 0.20

    def update_music(self):
        if not self.music:
            return

        if self.sound_enabled:
            self.music.play()
        else:
            self.music.stop()

    def play_sound(self, name):
        if not self.sound_enabled:
            return

        sound = self.sounds.get(name)

        if sound:
            sound.stop()
            sound.play()

    def start_level(self, number):
        self.game_screen.start_level(number)

    def complete_level(
        self, level, score, moves, seconds
    ):
        self.data["wins"] += 1

        self.data["coins"] += 10 + score // 100

        self.data["best"] = max(
            self.data["best"], score
        )

        if level == 3 and 4 not in self.data["unlocked"]:
            self.data["unlocked"].append(4)

        if level == 4 and 5 not in self.data["unlocked"]:
            self.data["unlocked"].append(5)

        record = {
            "name": self.player_name,
            "score": score,
            "level": level,
            "moves": moves,
            "time": seconds
        }

        self.data["leaderboard"].append(record)

        self.data["leaderboard"].sort(
            key=lambda x: x["score"],
            reverse=True
        )

        self.data["leaderboard"] = (
            self.data["leaderboard"][:10]
        )

        self.save_data()

    def on_stop(self):
        if self.music:
            self.music.stop()


if __name__ == "__main__":
    GhaniPuzzleApp().run()

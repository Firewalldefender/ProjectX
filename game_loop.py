import random
import time

from rich import box
from rich.align import Align
from rich.console import Console
from rich.control import Control
from rich.live import Live
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.rule import Rule
from rich.text import Text

from functions.combat import Combat
from functions.enemy_collection import EnemyCollection
from functions.level_collection import LevelCollection
from functions.player import Player
from functions.question_collection import QuestionCollection

console = Console(highlight=False)


# UI helpers
def slow_print(text: str):
    text_object = Text.from_markup(text)
    placeholder = Panel("")
    with Live(placeholder, console=console, refresh_per_second=20) as live:
        current_text = Text.from_markup("")
        for c in text_object:
            current_text += c
            live.update(Panel(current_text, expand=False))
            time.sleep(random.uniform(0.025, 0.075))


def play_animation(animation: list[str], loops: int, speed: float = 0.2):
    with Live(auto_refresh=False) as live:
        for i in range(loops):
            for frame in animation:
                centered_frame = Align.center(frame, vertical="middle")
                panel = Panel(centered_frame, box=box.MINIMAL)
                live.update(panel, refresh=True)
                # animation speed
                time.sleep(speed)


ANIMATION_1 = [
    r"""
     O /
    /|
    / \
    """,
    r"""
    \ O /
     \|/
      |
     / \
    """,
    r"""
     O
    /|\
     |
    / \
    """,
    r"""
    \O
     |\
    / \
    """,
]


class Game:
    def __init__(self):
        self.player = Player(name="Player")
        self.question_collection = QuestionCollection()
        self.levels = LevelCollection()
        self.enemies = EnemyCollection()
        self.current_level = "intro"

    def start(self):
        while True:
            console.print("\n" * console.height)
            console.print(Control.home())
            player_name = input("What is your name?: ")
            self.player.name = player_name
            if player_name.lower() == "kevin":
                self.player.name = "[#ff0000]M[/#ff0000][#ffaa00]E[/#ffaa00][#aaff00]G[/#aaff00][#00ff00]A[/#00ff00] [#00ffaa]K[/#00ffaa][#00aaff]e[/#00aaff][#0000ff]v[/#0000ff][#aa00ff]i[/#aa00ff][#ff00aa]n[/#ff00aa] 🦀"
            self.current_level = "intro"
            self.player.heal(100)
            self.question_collection.used_questions = set()

            while self.current_level not in ("victory", "defeat"):
                console.print("\n" * console.height)
                console.print(Control.home())
                self.run_level(self.current_level)

            if self.current_level == "victory":
                console.print("\n" * console.height)
                console.print(Control.home())
                console.print(
                    Align(
                        r"""
 __     ______  _    _  __          _______ _   _ 
 \ \   / / __ \| |  | | \ \        / /_   _| \ | |
  \ \_/ / |  | | |  | |  \ \  /\  / /  | | |  \| |
   \   /| |  | | |  | |   \ \/  \/ /   | | | . ` |
    | | | |__| | |__| |    \  /\  /   _| |_| |\  |
    |_|  \____/ \____/      \/  \/   |_____|_| \_|
                    """,
                        align="center",
                    )
                )
                play_animation(ANIMATION_1, 5)
                break
            else:
                console.print("\n" * console.height)
                console.print(Control.home())
                console.print(
                    Align(
                        r"""[red]
  Y     __     ______  _    _   _____  _____ ______ _____       Y
 ( )    \ \   / / __ \| |  | | |  __ \|_   _|  ____|  __ \     ( )
 / /     \ \_/ / |  | | |  | | | |  | | | | | |__  | |  | |    \ \
 \ \      \   /| |  | | |  | | | |  | | | | |  __| | |  | |    / /
 / /       | | | |__| | |__| | | |__| |_| |_| |____| |__| |    \ \
(_/        |_|  \____/ \____/  |_____/|_____|______|_____/      \_)
                        """,
                        align="center",
                    )
                )
                time.sleep(3)
                if not Confirm.ask("Do you want to try again?"):
                    break

    def run_level(self, level_id: str):
        level = self.levels.get(level_id)
        console.print(
            Rule(
                title=f"[bright_black]{level.name}[/bright_black]", style="bright_black"
            )
        )
        slow_print(level.display())
        choices_labels = []
        for i, c in enumerate(level.choices):
            console.print(
                Panel(f"[bold cyan]{i + 1}[/bold cyan] {c['text']}", expand=False),
                end=" ",
            )
            choices_labels.append(str(i + 1))
        print()

        player_choice = (
            int(Prompt.ask("Your choice", choices=choices_labels, case_sensitive=False))
            - 1
        )
        choice = level.choices[player_choice]

        if choice["combat"]:
            enemy_list = []
            for e in choice["enemies"]:
                enemy_id = e["id"]
                wave_count = e["waves"]
                enemy = self.enemies.get(enemy_id)
                enemy.waves = wave_count
                enemy.max_waves = wave_count
                enemy_list.append(enemy)
            combat_loop = Combat(
                self.player,
                enemy_list,
                self.question_collection,
            )
            player_won = combat_loop.run_combat()
            if not player_won:
                self.current_level = "defeat"
                return

        self.current_level = choice["next"]
        slow_print(choice["message"])
        time.sleep(3)

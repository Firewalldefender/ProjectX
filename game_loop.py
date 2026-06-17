from time import sleep
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from functions.combat import Combat
from functions.enemy_collection import EnemyCollection
from functions.player import Player
from functions.question_collection import QuestionCollection
from functions.level_collection import LevelCollection
from rich import print

console = Console(highlight=False)


class Game:
    def __init__(self):
        self.player = Player(name="Player")
        self.question_collection = QuestionCollection()
        self.levels = LevelCollection()
        self.enemies = EnemyCollection()
        self.current_level = "intro"

    def start(self):
        # TODO input validation
        player_name = input("What is your name?: ")
        self.player.name = player_name
        while self.current_level not in ("victory", "defeat"):
            self.run_level(self.current_level)
        if self.current_level == "victory":
            print("YOU WIN")
        else:
            console.clear()
            print(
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
            # restart
            self.current_level = "intro"
            self.player.heal(100)
            self.question_collection.used_questions = set()
            self.start()

    def run_level(self, level_id: str):
        level = self.levels.get(level_id)
        # layout = Layout()
        # layout.split(
        #     Layout(
        #         " ", name="margin", size=2
        #     ),  # without margin top border gets cut off
        #     Layout(name="story_text", ratio=2),
        #     Layout(name="choices", ratio=1),
        # )
        console.print(Panel(level.display()))
        choices_string = ""
        choices_labels = []
        for i, c in enumerate(level.choices):
            choices_string += f"{i + 1} {c['text']}"
            choices_labels.append(str(i + 1))
        # layout["choices"].update(choices_string)
        console.print(Panel(choices_string))
        # TODO input validation
        print()
        # player_choice = int(input("Your choice: ")) - 1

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
        console.print(Panel(choice["message"]))
        sleep(3)
        console.clear()

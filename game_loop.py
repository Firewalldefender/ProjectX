from rich.console import Console
from rich.layout import Layout

from functions.combat import Combat
from functions.enemy import Enemy
from functions.player import Player
from functions.question_collection import QuestionCollection
from levels.base_level import Level
from levels.level1 import Intro
from levels.level2 import Level2
from levels.level3 import Level3
from rich import print

console = Console()


class Game:
    def __init__(self):
        self.player = Player(name="Player")
        self.question_collection = QuestionCollection()
        self.levels = {}
        self.enemies = {}
        self.current_level = "Intro"
        self.load_levels()
        self.load_enemies()

    def load_levels(self):
        level_list = [Intro(), Level2(), Level3()]
        for level in level_list:
            self.levels[level.name] = level

    def load_enemies(self):
        enemies_list = [
            Enemy("SlitheringSnake", 20, "easy", 10),
            Enemy("WarriorWorm", 15, "easy", 15),
            Enemy("PythonsPartisan", 40, "medium", 20),
        ]
        for enemy in enemies_list:
            self.enemies[enemy.name] = enemy

    def start(self):
        # TODO input validation
        player_name = input("What is your name?: ")
        self.player.name = player_name
        while self.current_level not in ("victory", "defeat"):
            self.run_level(self.current_level)
        if self.current_level == "victory":
            print("YOU WIN")
        else:
            print("[red]YOU DIED")
            # TODO restart

    def run_level(self, level: Level):
        level = self.levels[level]
        layout = Layout()
        layout.split(
            Layout(
                " ", name="margin", size=2
            ),  # without margin top border gets cut off
            Layout(name="story_text", ratio=2),
            Layout(name="choices", ratio=1),
        )
        layout["story_text"].update(level.display())
        choices_string = ""
        for i, c in enumerate(level.choices):
            choices_string += f"{i + 1} {c['text']}"
        layout["choices"].update(choices_string)
        console.print(layout)
        # TODO input validation
        print()
        player_choice = int(input("Your choice: ")) - 1
        choice = level.choices[player_choice]

        if choice["combat"]:
            enemy_list = []
            for e in choice["enemies"]:
                name = e["name"]
                wave_count = e["waves"]
                enemy = self.enemies[name]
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
        print(choice["message"])

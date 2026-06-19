import copy
import time

from rich.align import Align
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

from functions.enemy import Enemy
from functions.player import Player
from functions.question import Question
from functions.question_collection import QuestionCollection

console = Console()


class Combat:
    def __init__(
        self,
        player: Player,
        enemies: list[Enemy],
        question_collection: QuestionCollection,
    ):
        self.player = player
        self.enemies = enemies
        self.question_collection = question_collection

    def render_player_panel(self, player: Player):
        # Create HP bar
        hp_ratio = player.health / player.max_health if player.max_health > 0 else 0
        bar_width = 25

        if hp_ratio > 0.5:
            bar_color = "green"
        elif hp_ratio > 0.25:
            bar_color = "yellow"
        else:
            bar_color = "red"

        filled = int(bar_width * hp_ratio)
        bar = (
            f"[{bar_color}]"
            + "█" * filled
            + " " * (bar_width - filled)
            + f"[/{bar_color}]"
        )

        # Create player panel
        return Panel(
            f"  [bold white]{player.name}[/bold white]\n\n"
            f"  HP: {bar}\n"
            f"  [dim]{player.health}/{player.max_health}[/dim]\n\n",
            title="[bold green]Player[/bold green]",
            border_style="green",
            padding=(1, 2),
        )

    def render_enemy_panel(self, enemies: list[Enemy]):
        lines = []
        for enemy in enemies:
            if not enemy.is_active():
                continue

            # Create HP bar
            hp_ratio = enemy.health / enemy.max_health if enemy.max_health > 0 else 0
            bar_width = 25

            if hp_ratio > 0.5:
                bar_color = "green"
            elif hp_ratio > 0.25:
                bar_color = "yellow"
            else:
                bar_color = "red"

            if enemy.id == "king_pythons_shield":
                bar_color = "blue"

            filled = int(bar_width * hp_ratio)
            bar = (
                f"[{bar_color}]"
                + "█" * filled
                + " " * (bar_width - filled)
                + f"[/{bar_color}]"
            )

            # Create line for each enemy
            enemy_name = f"  [bold white]{enemy.name}[/bold white]\n"
            if enemy.waves > 1:
                enemy_name = f"  [bold white]{enemy.waves}x[/bold white]" + enemy_name
            lines.append(
                f"{enemy_name}"
                f"  HP: {bar}\n"
                f"  [dim]{enemy.health}/{enemy.max_health}[/dim]\n"
                f"  Attack: {enemy.attack}"
            )

        # Create panel
        if not lines:
            return Panel(
                Text("No enemies remaining", style="dim"),
                title="[bold red]Enemies[/bold red]",
                border_style="red",
            )

        return Panel(
            "\n\n".join(lines),
            title="[bold red]Enemies[/bold red]",
            border_style="red",
            padding=(1, 2),
        )

    def render_question_panel(self, question: Question):
        labels = ["A", "B", "C", "D"]
        options_text = ""
        for i, opt in enumerate(question.options):
            options_text += f"[bold cyan]{labels[i]}[/bold cyan]  {opt}\n"

        content = f"{question.question}\n\n{options_text}"
        text = Text.from_markup(content)
        aligned = Align(text, "left")

        return Panel(
            aligned,
            title="[bold cyan]❓ Question[/bold cyan]",
            border_style="cyan",
            padding=(1, 4),
        )

    def print_combat_panel(
        self,
        player: Player,
        enemies: list[Enemy],
        question: Question,
        info_text: str = "",
        result: str = "",
    ):
        # console.clear()

        # Define combat panel layout
        layout = Layout()
        layout.split(
            Layout(
                " ", name="margin", size=1
            ),  # without margin top border gets cut off
            Layout(name="info_text", size=3),
            Layout(name="main", ratio=1),
        )

        layout["main"].split_row(
            Layout(name="player"),
            Layout(name="enemy"),
            Layout(name="question"),
        )

        # Only show info text if there is content
        if info_text:
            layout["info_text"].update(
                Panel(
                    Text(info_text, style="italic yellow"),
                    title="[bold red]COMBAT[/bold red]",
                    border_style="red",
                    padding=(0, 2),
                )
            )
        else:
            layout["info_text"].update(Layout())  # reserve space

        # get content for player and enemy panels
        layout["player"].update(self.render_player_panel(player))
        layout["enemy"].update(self.render_enemy_panel(enemies))

        # get content for question panel
        if question:
            layout["question"].update(self.render_question_panel(question))
        else:
            layout["question"].update(
                Panel(
                    "✨ All enemies defeated! ✨",
                    title="[bold green]Victory[/bold green]",
                    border_style="green",
                    padding=(1, 2),
                )
            )

        console.print(layout)

        # Print result message (correct/wrong) under combat panel
        # if result:
        #     console.print()
        #     console.print(result)

    def run_combat(self):
        # Make copy of enemies so we don't have to worry about resetting them
        active_enemies = [copy.deepcopy(e) for e in self.enemies]
        active_enemies = [e for e in active_enemies if e.is_active()]

        info_text = "⚔ Battle begins!"

        # Load question and mark used
        question = self.question_collection.get_question(active_enemies[0].difficulty)
        self.question_collection.mark_used(question.id)

        # Create combat panel
        self.print_combat_panel(self.player, active_enemies, question, info_text)

        labels = {"A": 0, "B": 1, "C": 2, "D": 3}

        while True:
            active = [e for e in active_enemies if e.is_active()]
            if not active:
                # Extra victory combat panel after defeating all enemies, could be removed
                self.print_combat_panel(
                    self.player,
                    active_enemies,
                    question,
                    info_text="✨ All enemies defeated! ✨",
                    result="[bold green]✨ Victory! ✨[/bold green]",
                )
                return True

            if not self.player.is_alive():
                # Extra combat panel on death, could be removed
                self.print_combat_panel(
                    self.player,
                    active_enemies,
                    question,
                    info_text=f"💀 You were defeated by {active[0].name}!",
                    result="[bold red on white]💀 YOU DIED 💀[/bold red on white]",
                )
                return False

            # Get next enemy
            current_enemy = active[0]

            # Print prompt below the combat panel
            answer = Prompt.ask(
                "Your answer", choices=["A", "B", "C", "D"], case_sensitive=False
            )

            result_text = ""
            if labels.get(answer) == question.answer:
                current_enemy.take_damage(current_enemy.attack)
                info_text = f"✅ Correct! You deal {current_enemy.attack} damage to {current_enemy.name}!"
                result_text = f"[bold green]✅ Correct! You deal {current_enemy.attack} damage![/bold green]"
            else:
                if current_enemy.id == "king_pythons_shield":
                    current_enemy.reset()
                self.player.take_damage(current_enemy.attack)
                info_text = f"❌ Wrong! {current_enemy.name} deals {current_enemy.attack} damage to you!"
                result_text = f"[bold red]❌ Wrong! {current_enemy.name} deals {current_enemy.attack} damage![/bold red]"

            # Check if all enemies are dead before loading new question
            active = [e for e in active_enemies if e.is_active()]
            if not active:
                # Extra victory combat panel after defeating all enemies, could be removed
                self.print_combat_panel(
                    self.player,
                    active_enemies,
                    question=None,
                    info_text="✨ All enemies defeated! ✨",
                )
                return True

            # Get new question and mark used
            question = self.question_collection.get_question(current_enemy.difficulty)
            self.question_collection.mark_used(question.id)

            # Next combat panel with result from previous
            self.print_combat_panel(
                self.player,
                active_enemies,
                question,
                info_text=info_text,
                result=result_text,
            )

            time.sleep(1.5)

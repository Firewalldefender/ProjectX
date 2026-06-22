import copy
from time import sleep

from rich.console import Console, Group
from rich.control import Control
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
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
                f"{enemy_name}\n"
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
                padding=(1, 2),
            )

        return Panel(
            "\n\n".join(lines),
            title="[bold red]Enemies[/bold red]",
            border_style="red",
            padding=(1, 2),
        )

    def render_question_panel(self, question: Question):
        labels = ["A", "B", "C", "D"]

        table_layout = Table.grid(expand=False, padding=1)
        table_layout.add_column(ratio=1)
        table_layout.add_column(ratio=1)

        for i, opt in enumerate(question.options):
            table_layout.add_row(f"[bold cyan]{labels[i]}[/bold cyan]", f"{opt}")

        layout_group = Group(f"{question.question}", "", table_layout)

        return Panel(
            layout_group,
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
        explanation: str = "",
    ):

        table_layout = Table.grid(expand=False)
        table_layout.add_column(ratio=1)
        table_layout.add_column(ratio=1)
        table_layout.add_column(ratio=1)

        table_layout.add_row(
            self.render_player_panel(player),
            self.render_enemy_panel(enemies),
            self.render_question_panel(question)
            if question
            else Panel(
                "",
                title="[bold cyan]❓ Question[/bold cyan]",
                border_style="cyan",
                padding=(1, 4),
            ),
        )

        ui_elements = [
            "",  # Margin top
            Panel(
                Text(info_text, style="italic yellow"),
                title="[bold red]COMBAT[/bold red]",
                border_style="red",
                padding=(0, 2),
            ),
        ]
        if explanation:
            ui_elements.append(
                Panel(
                    explanation,
                    border_style="cyan",
                    padding=(0, 2),
                )
            )
        ui_elements.extend(
            [
                "",  # Spacer
                table_layout,
            ]
        )
        console.print(Group(*ui_elements))

    def run_combat(self):
        labels = {"A": 0, "B": 1, "C": 2, "D": 3}
        info_text = "⚔ Battle begins!"
        explanation = ""

        # Make copy of enemies so we don't have to worry about resetting them
        active_enemies = [copy.deepcopy(e) for e in self.enemies]

        while True:
            active_enemies = [e for e in active_enemies if e.is_active()]

            current_enemy = active_enemies[0]

            # Load question and mark used
            question = self.question_collection.get_question(current_enemy.difficulty)
            self.question_collection.mark_used(question.id)

            # Create combat panel
            console.print("\n" * console.height)
            console.print(Control.home())
            self.print_combat_panel(
                self.player, active_enemies, question, info_text, explanation
            )

            # Print prompt below the combat panel
            answer = Prompt.ask(
                "Your answer", choices=["A", "B", "C", "D"], case_sensitive=False
            )

            if labels.get(answer) == question.answer:
                current_enemy.take_damage(current_enemy.attack)
                info_text = f"✅ Correct! You deal {current_enemy.attack} damage to {current_enemy.name}!"
            else:
                if current_enemy.id == "king_pythons_shield":
                    current_enemy.reset()
                self.player.take_damage(current_enemy.attack)
                info_text = f"❌ Wrong! {current_enemy.name} deals {current_enemy.attack} damage to you!"

            explanation = "💡 " + question.explanation

            if not self.player.is_alive():
                # Extra combat panel on death, could be removed
                console.print("\n" * console.height)
                console.print(Control.home())
                self.print_combat_panel(
                    self.player,
                    active_enemies,
                    question=None,
                    info_text=f"💀 You were defeated by {current_enemy.name}!",
                    explanation=explanation,
                )
                sleep(3)
                return False

            # Check if all enemies are dead before loading new question
            active_enemies = [e for e in active_enemies if e.is_active()]
            if not active_enemies:
                # Extra victory combat panel after defeating all enemies, could be removed
                console.print("\n" * console.height)
                console.print(Control.home())
                self.print_combat_panel(
                    self.player,
                    active_enemies,
                    question=None,
                    info_text="✨ All enemies defeated! ✨",
                    explanation=explanation,
                )
                return True

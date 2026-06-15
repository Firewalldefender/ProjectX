from levels.base_level import Level
from rich import print

# The Constricting Entrance


class Level4(Level):
    def __init__(self):
        super().__init__(name="level4")

        self.choices = [
            {
                "text": "Enter and fight the Boss",
                "next": "victory",
                "combat": True,
                "enemies": [
                    {"name": "SlitheringSnake", "waves": 1},
                ],
                "message": " ",
            },
        ]

    def display(self):
        print(
            "You made it through the poisonous pathways and finally found 'The Constricting Entrance', which directly leads you to KING PYTHON."
        )

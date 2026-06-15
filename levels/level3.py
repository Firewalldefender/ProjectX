from levels.base_level import Level
from rich import print

# The Poisonous Pathways


class Level3(Level):
    def __init__(self):
        super().__init__(name="level3")

        self.choices = [
            {
                "text": "The first Entrance, a smaller hole with a damaged Door.\n",
                "next": "level4",
                "combat": True,
                "enemies": [
                    {"name": "PyroPython", "waves": 2},
                    {"name": "CreepingCobra", "waves": 1},
                ],
                "message": "You took the first Entrance and successfully killed all enemies.",
            },
            {
                "text": "The second Entrance is a big archway with no door. You hear a mysterious noise\n",
                "next": "level4",  # dead end
                "combat": False,
                "enemies": [],
                "message": "You took the second Entrance, it wa a trap...",
            },
            {
                "text": "The third Entrance, a normal door with a golden knob.",
                "next": "level4",
                "combat": False,
                "enemies": [
                    {"name": "PyroPython", "waves": 1},
                    {"name": "KingPythonsGuard", "waves": 1},
                ],
                "message": "You took the third Entrance, met KingPython's Guard and defeated him",
            },
        ]

    def display(self):
        print(
            "The hatchery stays behind, but the danger only comes closer. With a pungent smell in the air and statues of cobras, you know you've reached 'The Poisonous Pathways'. You Notice 3 Entrances..."
        )

import json

from functions.level import Level


class LevelCollection:
    def __init__(self):
        self.levels = self.load_levels()

    def load_levels(self):
        with open("data/levels.json", "r") as file:
            data = json.load(file)
        levels = []
        for lvl in data["levels"]:
            level = Level(
                id=lvl["id"],
                name=lvl["name"],
                description=lvl["description"],
                choices=lvl["choices"],
            )
            levels.append(level)
        return {level.id: level for level in levels}

    def get(self, level_id):
        return self.levels.get(level_id)

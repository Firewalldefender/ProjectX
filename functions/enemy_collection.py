import json

from functions.enemy import Enemy


class EnemyCollection:
    def __init__(self):
        self.enemies = self.load_enemies()

    def load_enemies(self):
        with open("data/enemies.json", "r") as file:
            data = json.load(file)
        enemies = {}
        for e in data["enemies"]:
            enemy = Enemy(
                id=e["id"],
                name=e["name"],
                health=e["health"],
                difficulty=e["difficulty"],
                attack=e["attack"],
            )
            enemies[enemy.id] = enemy
        return enemies

    def get(self, enemy_id):
        return self.enemies[enemy_id]

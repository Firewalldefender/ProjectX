# ProjectX

A terminal-based Python quiz adventure game. You wake up in King Python's dungeon and must escape by answering Python programming questions correctly.
This was made as a small cooperative Python learning project.

## Features

- **Branching story** with multiple paths and choices
- **Turn-based combat** correct answers deal damage to enemies, wrong answers deal damage to you
- **Rich styling** for story text and combat UI layout

## Requirements

- Python 3.11+
- pip

## Installation

1. **Clone repository:**

   ```bash
   git clone https://github.com/Firewalldefender/ProjectX.git
   ```

2. **Create a virtual environment:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the game:**

   ```bash
   python3 main.py
   ```

## How to Play

1. Enter your name when prompted.
2. Read the level description and choose an option (type `1`, `2`, `3`, etc.).
3. If a choice leads to combat, you'll face enemies one at a time.
4. A multiple-choice question (A–D) appears for each enemy turn:
   - **Correct answer** → you deal damage to the enemy.
   - **Wrong answer** → the enemy deals damage to you.
5. Defeat all enemies to advance. If your HP reaches zero, you're defeated and can restart.
6. Reach King Python and defeat him to win.

## Project Structure

```
.
├── main.py                  # Entry point
├── game_loop.py             # Game class, UI rendering, level flow
├── functions/               # Core game logic
│   ├── player.py            # Player model
│   ├── enemy.py             # Enemy model
│   ├── combat.py            # Turn-based combat loop and UI rendering
│   ├── level.py             # Level data model
│   ├── question.py          # Question data model
│   ├── enemy_collection.py  # Loads enemies from JSON
│   ├── level_collection.py  # Loads levels from JSON
│   └── question_collection.py # Loads questions, tracks used ones
├── data/                    # Game data files
│   ├── enemies.json         # Enemy definitions
│   ├── levels.json          # Story levels and choices
│   └── questions.json       # Quiz questions
└── requirements.txt         # Python dependencies
```

## Dependencies

| Package | Purpose                             |
| ------- | ----------------------------------- |
| `rich`  | Text styling, combat UI, animations |

## Game Data

### Levels (`data/levels.json`)

Each level defines a scene with a description and choices. Choices can lead to another level, trigger combat, or end the game (victory/defeat).

### Enemies (`data/enemies.json`)

Each enemy has an ID, name, health, attack power, difficulty tier, and wave count. Wave-based enemies resurrect when their HP is reduced to zero.

### Questions (`data/questions.json`)

Each question has an ID, difficulty, the question text, four options (A–D), the correct answer index, and an explanation. Questions are randomly selected from the pool for the matching difficulty tier and are not repeated within a single playthrough.

## Troubleshooting

- **Combat panel looks cut off:** Resize your terminal — the layout adapts to available width/height.

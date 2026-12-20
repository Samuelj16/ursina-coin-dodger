# 3D Coin Collector / Obstacle Dodger

A beginner-friendly 3D game built with Python and the [Ursina Engine](https://www.ursinaengine.org/).

## Controls
- **`A` / `D`** or **`←` / `→`**: Move left and right
- **`Space`**: Jump over orange low bars and magenta cubes
- **`R`**: Restart after Game Over
- **`Escape`**: Quit

## Features
- Random golden coins, tall red pillars (dodge), orange wide bars (jump), and magenta cubes
- Rising speed difficulty with each coin collected
- Persistent high score saved locally to `highscore.txt`
- Glowing cyan Shield power-up with a 5-second countdown timer

## How to Run
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

## Python Concepts Practiced
Variables & 3D coordinates, `update()` game loop & `time.dt`, `if/elif/else` conditionals & collisions, lists & `for` loops, game state & `Text` UI, vertical velocity & gravity, file I/O (`open()`/`try`/`except`), dictionaries (`OBSTACLE_TYPES`), and countdown timers.

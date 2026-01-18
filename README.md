# Spaceship Game

A turn-based strategy game where players command fleets of starships and starbases.

## Overview

This game implements a spaceship combat system where players control fleets consisting of:
- **Starships**: Mobile combat units that can move, attack, dock, and repair
- **Starbases**: Stationary defensive structures that can dock ships and provide repair facilities

## Features

- Ship movement between sectors
- Combat system with attack and defense calculations
- Docking mechanics (ships can dock at friendly starbases)
- Repair system with cooldown periods
- Fleet coordination (move all ships, attack with all ships)
- Comprehensive logging and error handling

## Requirements

- Python 3.8 or higher

## Running the Game

Simply run the main script:

```bash
python main.py
```

This will execute the complete scenario demonstrating all game mechanics.

## Game Mechanics

### Starships

- **Movement**: Ships can move between sectors when not docked
- **Combat**: Ships attack with strength based on their health
- **Defense**: Defense is calculated from both health and crew
- **Docking**: Ships can dock at friendly starbases in the same sector
- **Repair**: Docked ships can repair to full health (with cooldown)

### Starbases

- **Defense**: Base defense scales with health, plus boost from docked ships
- **Docking**: Can dock multiple friendly ships
- **Destruction**: When destroyed, all docked ships are also disabled

### Combat

- Damage = max(attack_strength - defense_strength, 5.0)
- Ships also take crew damage proportional to health damage
- Minimum 1 crew member always survives

## Code Structure

```
spaceship_game/
├── constants.py      # All game constants and default values
├── exceptions.py     # Custom exception classes
├── models.py         # Core game entities (Starship, Starbase, Fleet)
├── display.py        # Status display and formatting
├── main.py           # Main scenario runner
└── README.md         # This file
```

## Default Values

### Starships
- Max Crew: 10
- Max Health: 100
- Max Attack: 30
- Max Defense: 10

### Starbases
- Max Health: 500
- Max Defense: 20

## Logging

The game includes comprehensive logging. Set the logging level to see more details:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Error Handling

The game includes custom exceptions for better error messages:
- `InvalidActionError`: Invalid action attempted
- `InvalidTargetError`: Invalid attack target
- `DockingError`: Docking failed
- `MovementError`: Movement failed


"""
Game constants and default values.

This module contains all the magic numbers and default values
used throughout the game, making them easy to modify and maintain.
"""

# Starship default values
DEFAULT_STARSHIP_MAX_CREW = 10
DEFAULT_STARSHIP_MAX_HEALTH = 100.0
DEFAULT_STARSHIP_MAX_ATTACK = 30.0
DEFAULT_STARSHIP_MAX_DEFENCE = 10.0

# Starbase default values
DEFAULT_STARBASE_MAX_HEALTH = 500.0
DEFAULT_STARBASE_MAX_DEFENCE = 20.0

# Combat constants
MIN_ATTACK_DAMAGE = 5.0
MIN_CREW_AFTER_DAMAGE = 1

# Repair cooldown thresholds (health ratios)
REPAIR_COOLDOWN_CRITICAL = 0.25  # < 25% health = 4 turns
REPAIR_COOLDOWN_SEVERE = 0.5    # < 50% health = 3 turns
REPAIR_COOLDOWN_MODERATE = 0.75 # < 75% health = 2 turns
# >= 75% health = 1 turn

# Repair cooldown durations (in actions to skip)
REPAIR_COOLDOWN_4_TURNS = 4
REPAIR_COOLDOWN_3_TURNS = 3
REPAIR_COOLDOWN_2_TURNS = 2
REPAIR_COOLDOWN_1_TURN = 1

# Default fleet configuration
DEFAULT_SHIPS_PER_FLEET = 3
DEFAULT_STARBASES_PER_FLEET = 1

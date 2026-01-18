"""
Display utilities for showing game status.

This module handles all the formatting and presentation of game state
to make it easy to read and understand what's happening.
"""

from models import Fleet


def format_ship_status(ship) -> str:
    """Format a single ship's status into a readable string."""
    status = "DISABLED" if ship.is_disabled else "ACTIVE"
    docked_info = ""
    
    if ship.starbase:
        docked_info = f" (docked at {ship.starbase.name})"
    
    return (
        f"  Ship {ship.name}: "
        f"health={ship.current_health:.1f}, "
        f"crew={ship.current_crew}, "
        f"sector={ship.sector}, "
        f"status={status}{docked_info}"
    )


def format_starbase_status(starbase) -> str:
    """Format a starbase's status into a readable string."""
    return (
        f"  Starbase {starbase.name}: "
        f"health={starbase.current_health:.1f}, "
        f"defence={starbase.current_defence_strength:.1f}, "
        f"docked_ships={len(starbase.docked_ships)}"
    )


def describe_fleet(fleet: Fleet) -> None:
    """Print detailed information about a fleet."""
    print(f"\n{fleet.player} Fleet")
    
    # Show all starbases
    for base in fleet.starbases:
        print(format_starbase_status(base))
    
    # Show all ships
    for ship in fleet.starships:
        print(format_ship_status(ship))


def print_game_status(player1: Fleet, player2: Fleet) -> None:
    """Print the current status of both fleets."""
    print("\n=== Current Game Status ===")
    describe_fleet(player1)
    describe_fleet(player2)
    print("===========================")

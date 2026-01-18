"""
Main game scenario runner.

This module runs the required game scenario demonstrating all
the core game mechanics in action.
"""

import logging
import sys

from constants import DEFAULT_SHIPS_PER_FLEET, DEFAULT_STARBASES_PER_FLEET
from display import print_game_status
from exceptions import DockingError, InvalidActionError, InvalidTargetError
from models import Fleet, Starbase, Starship

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


def create_default_fleet(player: str, sector: str) -> Fleet:
    """
    Create a fleet with default configuration.
    
    Creates one starbase and the default number of ships,
    all in the specified sector.
    
    Args:
        player: Name of the player
        sector: Starting sector for all units
        
    Returns:
        A new Fleet with default units
    """
    starbase = Starbase(
        name=f"{player} Starbase",
        player=player,
        sector=sector
    )
    
    ships = [
        Starship(
            name=f"{player} Ship {i+1}",
            player=player,
            sector=sector
        )
        for i in range(DEFAULT_SHIPS_PER_FLEET)
    ]
    
    fleet = Fleet(player=player, starships=ships, starbases=[starbase])
    logger.info(
        f"Created {player} fleet: "
        f"{len(ships)} ships, {len(fleet.starbases)} starbase in {sector}"
    )
    
    return fleet


def execute_attack_sequence(
    attacker: Starship,
    target: Starship,
    num_attacks: int
) -> None:
    """
    Execute multiple attacks from one ship to another.
    
    Args:
        attacker: The ship doing the attacking
        target: The ship being attacked
        num_attacks: Number of times to attack
    """
    print(
        f"\n{attacker.name} attacks {target.name} "
        f"{num_attacks} time(s) in {target.sector}..."
    )
    
    for i in range(num_attacks):
        try:
            attacker.attack(target)
        except InvalidTargetError as e:
            logger.error(f"Attack {i+1} failed: {e}")
            break


def dock_ships(ships: list[Starship], starbase: Starbase) -> None:
    """
    Dock multiple ships at a starbase.
    
    Args:
        ships: List of ships to dock
        starbase: The starbase to dock at
    """
    print(f"\nDocking {len(ships)} ship(s) at {starbase.name}...")
    
    for ship in ships:
        try:
            ship.dock(starbase)
        except DockingError as e:
            logger.error(f"Failed to dock {ship.name}: {e}")


def repair_ship(ship: Starship) -> None:
    """
    Repair a docked ship.
    
    Args:
        ship: The ship to repair
    """
    try:
        ship.repair()
    except InvalidActionError as e:
        logger.error(f"Failed to repair {ship.name}: {e}")


def find_undocked_ship(fleet: Fleet) -> Starship | None:
    """
    Find the first undocked ship in a fleet.
    
    Args:
        fleet: The fleet to search
        
    Returns:
        The first undocked ship, or None if none found
    """
    for ship in fleet.starships:
        if ship.starbase is None:
            return ship
    return None


def count_active_attackers(fleet: Fleet, target_sector: str) -> int:
    """
    Count how many ships can attack in a given sector.
    
    Args:
        fleet: The fleet to check
        target_sector: The sector to check
        
    Returns:
        Number of active, undocked ships in that sector
    """
    return sum(
        1 for ship in fleet.starships
        if not ship.is_disabled
        and ship.starbase is None
        and ship.sector == target_sector
    )


def attack_until_destroyed(
    attacking_fleet: Fleet,
    target: Starbase,
    other_fleet: Fleet,
    max_rounds: int = 100
) -> bool:
    """
    Attack a starbase until it's destroyed or no attackers remain.
    
    Args:
        attacking_fleet: The fleet doing the attacking
        target: The starbase to attack
        other_fleet: The other fleet (for display purposes)
        max_rounds: Maximum number of attack rounds (safety limit)
        
    Returns:
        True if target was destroyed, False otherwise
    """
    print(
        f"\n{attacking_fleet.player} fleet attacks "
        f"{target.name} until it is destroyed..."
    )
    
    round_counter = 1
    
    while not target.is_disabled and round_counter <= max_rounds:
        print(f"\n-- Attack round {round_counter} --")
        
        # Check if we have any attackers
        active_count = count_active_attackers(attacking_fleet, target.sector)
        if active_count == 0:
            print("No active attackers remaining.")
            break
        
        # Execute fleet attack
        attacking_fleet.attack_target(target)
        print_game_status(attacking_fleet, other_fleet)
        
        round_counter += 1
    
    if target.is_disabled:
        print(f"\n{target.name} has been destroyed!")
        return True
    else:
        print("\nAttack ended without destroying the starbase.")
        return False


def run_scenario() -> None:
    """
    Run the complete game scenario as specified in requirements.
    
    This executes all the required steps:
    1. Create both fleets
    2. Move Player 1 ships to Sector 2
    3. Dock Player 2 ships
    4. Attack sequence
    5. Repair sequence
    6. Final battle
    """
    logger.info("Starting game scenario...")
    
    # Step 1: Create fleets
    player1_fleet = create_default_fleet("Player 1", "Sector 1")
    player2_fleet = create_default_fleet("Player 2", "Sector 2")
    
    print("\nInitial setup complete.")
    print_game_status(player1_fleet, player2_fleet)
    
    # Get starbase references
    player1_starbase = player1_fleet.starbases[0]
    player2_starbase = player2_fleet.starbases[0]
    
    # Step 2: Move Player 1 ships to Sector 2
    print("\nMoving all Player 1 ships to Sector 2...")
    player1_fleet.mobilise_to_sector("Sector 2")
    print_game_status(player1_fleet, player2_fleet)
    
    # Step 3: Dock two Player 2 ships
    ships_to_dock = player2_fleet.starships[:2]
    dock_ships(ships_to_dock, player2_starbase)
    print_game_status(player1_fleet, player2_fleet)
    
    # Step 4: Attack remaining undocked ship
    remaining_enemy_ship = find_undocked_ship(player2_fleet)
    if remaining_enemy_ship:
        attacking_ship = player1_fleet.starships[0]
        execute_attack_sequence(attacking_ship, remaining_enemy_ship, 2)
        print_game_status(player1_fleet, player2_fleet)
    
    # Step 5: Dock and repair the damaged ship
    if remaining_enemy_ship:
        print(
            f"\nDocking and repairing {remaining_enemy_ship.name} "
            f"at {player2_starbase.name}..."
        )
        try:
            remaining_enemy_ship.dock(player2_starbase)
            repair_ship(remaining_enemy_ship)
        except (DockingError, InvalidActionError) as e:
            logger.error(f"Repair sequence failed: {e}")
        
        print_game_status(player1_fleet, player2_fleet)
    
    # Step 6: Attack starbase until destroyed
    attack_until_destroyed(player1_fleet, player2_starbase, player2_fleet)
    
    if player2_starbase.is_disabled:
        print(f"\n{player2_starbase.name} has been destroyed. Player 2 is defeated!")
    else:
        print("\nAttack ended without destroying the starbase.")
    
    logger.info("Game scenario completed.")


if __name__ == "__main__":
    run_scenario()



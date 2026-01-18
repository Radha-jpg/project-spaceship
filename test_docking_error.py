"""
Test script to verify docking error handling.

This test attempts to dock a Player 1 ship at a Player 2 starbase,
which should fail and raise a DockingError.
"""

import logging
import sys

from display import print_game_status
from exceptions import DockingError
from models import Fleet, Starbase, Starship

# Configure logging to see what happens
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


def test_enemy_docking() -> None:
    """
    Test that ships cannot dock at enemy starbases.
    
    This should raise a DockingError when attempting to dock
    a Player 1 ship at a Player 2 starbase.
    """
    print("=" * 60)
    print("TEST: Attempting to dock Player 1 ship at Player 2 starbase")
    print("=" * 60)
    
    # Create a Player 1 ship in Sector 1
    player1_ship = Starship(
        name="Player 1 Ship 1",
        player="Player 1",
        sector="Sector 1"
    )
    
    # Create a Player 2 starbase in Sector 1 (same sector)
    player2_starbase = Starbase(
        name="Player 2 Starbase",
        player="Player 2",
        sector="Sector 1"
    )
    
    print(f"\nCreated {player1_ship.name} in {player1_ship.sector}")
    print(f"Created {player2_starbase.name} in {player2_starbase.sector}")
    print(f"\nShip owner: {player1_ship.player}")
    print(f"Starbase owner: {player2_starbase.player}")
    
    # Try to dock - this should fail
    print("\n" + "-" * 60)
    print("Attempting to dock Player 1 ship at Player 2 starbase...")
    print("-" * 60)
    
    try:
        player1_ship.dock(player2_starbase)
        print("ERROR: Docking succeeded when it should have failed!")
        print("This is a bug - ships should not dock at enemy starbases.")
    except DockingError as e:
        print(f"\n[SUCCESS] DockingError raised as expected!")
        print(f"  Error message: {e}")
        print("\nThis is the correct behavior - ships cannot dock at enemy starbases.")
    except Exception as e:
        print(f"\n[FAILED] UNEXPECTED ERROR: {type(e).__name__}: {e}")
        print("Expected DockingError but got a different exception.")
    
    print("\n" + "=" * 60)
    print("Test completed.")
    print("=" * 60)


def test_same_sector_different_players() -> None:
    """
    Additional test: Verify ships in same sector but different players
    cannot dock at each other's starbases.
    """
    print("\n\n" + "=" * 60)
    print("ADDITIONAL TEST: Multiple scenarios")
    print("=" * 60)
    
    # Test 1: Same sector, different players
    print("\n1. Testing same sector, different players:")
    ship1 = Starship(name="P1 Ship", player="Player 1", sector="Sector 1")
    base2 = Starbase(name="P2 Base", player="Player 2", sector="Sector 1")
    
    try:
        ship1.dock(base2)
        print("   [FAILED] Should not dock")
    except DockingError as e:
        print(f"   [PASSED] {e}")
    
    # Test 2: Different sector, same player (should fail due to sector)
    print("\n2. Testing different sector, same player:")
    ship1 = Starship(name="P1 Ship", player="Player 1", sector="Sector 1")
    base1 = Starbase(name="P1 Base", player="Player 1", sector="Sector 2")
    
    try:
        ship1.dock(base1)
        print("   [FAILED] Should not dock (different sectors)")
    except DockingError as e:
        print(f"   [PASSED] {e}")
    
    # Test 3: Same sector, same player (should succeed)
    print("\n3. Testing same sector, same player:")
    ship1 = Starship(name="P1 Ship", player="Player 1", sector="Sector 1")
    base1 = Starbase(name="P1 Base", player="Player 1", sector="Sector 1")
    
    try:
        ship1.dock(base1)
        print(f"   [PASSED] Successfully docked at {base1.name}")
        print(f"   Ship is now docked: {ship1.starbase is not None}")
    except DockingError as e:
        print(f"   [FAILED] Should have docked - {e}")


if __name__ == "__main__":
    test_enemy_docking()
    test_same_sector_different_players()

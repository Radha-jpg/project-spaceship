"""
Game models: Starship, Starbase, and Fleet.

This module defines the core game entities and their behaviors.
All game logic for ships, starbases, and fleets is contained here.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from math import floor
from typing import List, Optional, Protocol, Union

from constants import (
    DEFAULT_STARBASE_MAX_DEFENCE,
    DEFAULT_STARBASE_MAX_HEALTH,
    DEFAULT_STARSHIP_MAX_ATTACK,
    DEFAULT_STARSHIP_MAX_CREW,
    DEFAULT_STARSHIP_MAX_DEFENCE,
    DEFAULT_STARSHIP_MAX_HEALTH,
    MIN_ATTACK_DAMAGE,
    MIN_CREW_AFTER_DAMAGE,
    REPAIR_COOLDOWN_1_TURN,
    REPAIR_COOLDOWN_2_TURNS,
    REPAIR_COOLDOWN_3_TURNS,
    REPAIR_COOLDOWN_4_TURNS,
    REPAIR_COOLDOWN_CRITICAL,
    REPAIR_COOLDOWN_MODERATE,
    REPAIR_COOLDOWN_SEVERE,
)
from exceptions import DockingError, InvalidActionError, InvalidTargetError

# Set up logging
logger = logging.getLogger(__name__)


class Target(Protocol):
    """
    Protocol defining what can be attacked.
    
    Any object that implements this protocol can be targeted
    by starships in combat.
    """
    player: str
    sector: str
    current_health: float
    max_health: float

    @property
    def current_defence_strength(self) -> float:  # pragma: no cover - protocol only
        """Calculate the current defensive capability."""
        ...


@dataclass
class Starship:
    """
    A starship that can move, attack, dock, and repair.
    
    Starships are the primary combat units. They can move between sectors,
    attack enemy ships and starbases, dock at friendly starbases for protection,
    and repair when docked.
    
    Attributes:
        name: Unique identifier for this ship
        player: Which player owns this ship
        sector: Current location sector
        max_attack_strength: Maximum attack power when fully healthy
        max_defence_strength: Maximum defensive capability
        max_crew: Maximum crew capacity
        max_health: Maximum health points
        current_health: Current health (0 = disabled)
        current_crew: Current crew count (affects defense)
        starbase: Starbase this ship is docked at (None if undocked)
        _actions_to_skip: Internal counter for repair cooldown
    """
    name: str
    player: str
    sector: str
    max_attack_strength: float = DEFAULT_STARSHIP_MAX_ATTACK
    max_defence_strength: float = DEFAULT_STARSHIP_MAX_DEFENCE
    max_crew: int = DEFAULT_STARSHIP_MAX_CREW
    max_health: float = DEFAULT_STARSHIP_MAX_HEALTH

    current_health: float = DEFAULT_STARSHIP_MAX_HEALTH
    current_crew: int = DEFAULT_STARSHIP_MAX_CREW
    starbase: Optional[Starbase] = None
    _actions_to_skip: int = 0

    @property
    def is_disabled(self) -> bool:
        """Check if the ship is disabled (health <= 0)."""
        return self.current_health <= 0

    @property
    def current_attack_strength(self) -> float:
        """
        Calculate current attack strength based on health.
        
        Attack strength scales linearly with health.
        Disabled ships have zero attack power.
        """
        if self.is_disabled:
            return 0.0
        
        health_ratio = self.current_health / self.max_health
        return abs(self.max_attack_strength * health_ratio)

    @property
    def current_defence_strength(self) -> float:
        """
        Calculate current defense strength based on health and crew.
        
        Defense is a combination of ship health and crew effectiveness.
        Disabled ships have zero defense.
        """
        if self.is_disabled:
            return 0.0
        
        numerator = self.current_health + self.current_crew
        denominator = self.max_health + self.max_crew
        return abs(self.max_defence_strength * (numerator / denominator))

    def _consume_if_repairing(self) -> bool:
        """
        Check if ship is in repair cooldown and consume one action.
        
        Returns True if action should be skipped due to cooldown.
        """
        if self._actions_to_skip <= 0:
            return False
        
        self._actions_to_skip -= 1
        logger.debug(
            f"{self.name} in repair cooldown, {self._actions_to_skip} actions remaining"
        )
        return True

    def move_to_sector(self, new_sector: str) -> None:
        """
        Move ship to a new sector.
        
        Ships can only move if they're not disabled, not in repair cooldown,
        and not currently docked at a starbase.
        
        Args:
            new_sector: The sector to move to
        """
        if self.is_disabled:
            logger.warning(f"{self.name} cannot move: ship is disabled")
            return
        
        if self._consume_if_repairing():
            logger.info(f"{self.name} cannot move: in repair cooldown")
            return
        
        if self.starbase is not None:
            logger.warning(
                f"{self.name} cannot move: docked at {self.starbase.name}"
            )
            return
        
        old_sector = self.sector
        self.sector = new_sector
        logger.info(f"{self.name} moved from {old_sector} to {new_sector}")

    def dock(self, starbase: Starbase) -> None:
        """
        Dock this ship at a starbase.
        
        Ships can only dock at friendly starbases in the same sector.
        The ship must not be disabled, in cooldown, or already docked.
        The starbase must not be disabled.
        
        Args:
            starbase: The starbase to dock at
            
        Raises:
            DockingError: If docking conditions are not met
        """
        if self.is_disabled:
            raise DockingError(f"{self.name} cannot dock: ship is disabled")
        
        if self._consume_if_repairing():
            logger.info(f"{self.name} cannot dock: in repair cooldown")
            return
        
        if self.starbase is not None:
            raise DockingError(
                f"{self.name} cannot dock: already docked at {self.starbase.name}"
            )
        
        if starbase.player != self.player:
            raise DockingError(
                f"{self.name} cannot dock: {starbase.name} belongs to enemy player"
            )
        
        if starbase.sector != self.sector:
            raise DockingError(
                f"{self.name} cannot dock: {starbase.name} is in different sector"
            )
        
        if starbase.is_disabled:
            raise DockingError(
                f"{self.name} cannot dock: {starbase.name} is disabled"
            )
        
        self.starbase = starbase
        starbase.docked_ships.append(self)
        logger.info(f"{self.name} docked at {starbase.name}")

    def undock(self) -> None:
        """
        Undock this ship from its starbase.
        
        Ships can only undock if they're not disabled and not in cooldown.
        If the ship isn't in the starbase's docked list, we handle it gracefully.
        """
        if self.is_disabled:
            logger.warning(f"{self.name} cannot undock: ship is disabled")
            return
        
        if self._consume_if_repairing():
            logger.info(f"{self.name} cannot undock: in repair cooldown")
            return
        
        if self.starbase is None:
            logger.warning(f"{self.name} cannot undock: not docked")
            return
        
        starbase_name = self.starbase.name
        try:
            self.starbase.docked_ships.remove(self)
        except ValueError:
            logger.warning(
                f"{self.name} not found in {starbase_name}'s docked ships list"
            )
        
        self.starbase = None
        logger.info(f"{self.name} undocked from {starbase_name}")

    def repair(self) -> None:
        """
        Repair the ship to full health and crew.
        
        Ships can only repair when docked at a starbase.
        The repair cooldown depends on how damaged the ship was:
        - < 25% health: 4 actions
        - < 50% health: 3 actions
        - < 75% health: 2 actions
        - >= 75% health: 1 action
        
        Raises:
            InvalidActionError: If ship is not docked
        """
        if self.is_disabled:
            logger.warning(f"{self.name} cannot repair: ship is disabled")
            return
        
        if self.starbase is None:
            raise InvalidActionError(
                f"{self.name} cannot repair: must be docked at a starbase"
            )
        
        # Capture health before repair to determine cooldown duration
        health_before = self.current_health
        health_ratio = health_before / self.max_health

        # Restore to full health and crew
        self.current_health = self.max_health
        self.current_crew = self.max_crew

        # Set cooldown based on damage level
        if health_ratio < REPAIR_COOLDOWN_CRITICAL:
            self._actions_to_skip = REPAIR_COOLDOWN_4_TURNS
        elif health_ratio < REPAIR_COOLDOWN_SEVERE:
            self._actions_to_skip = REPAIR_COOLDOWN_3_TURNS
        elif health_ratio < REPAIR_COOLDOWN_MODERATE:
            self._actions_to_skip = REPAIR_COOLDOWN_2_TURNS
        else:
            self._actions_to_skip = REPAIR_COOLDOWN_1_TURN
        
        logger.info(
            f"{self.name} repaired to full health "
            f"(cooldown: {self._actions_to_skip} actions)"
        )

    def attack(self, target: Union["Starship", "Starbase"]) -> None:
        """
        Attack a target (ship or starbase).
        
        Ships can only attack enemies in the same sector.
        Docked ships cannot be attacked. The attacker must not be
        disabled, in cooldown, or docked.
        
        Damage is calculated as: max(attack_strength - defense_strength, 5.0)
        Ships also take crew damage proportional to health damage.
        
        Args:
            target: The ship or starbase to attack
            
        Raises:
            InvalidTargetError: If target is invalid or cannot be attacked
        """
        if self.is_disabled:
            logger.warning(f"{self.name} cannot attack: ship is disabled")
            return
        
        if self._consume_if_repairing():
            logger.info(f"{self.name} cannot attack: in repair cooldown")
            return
        
        if self.starbase is not None:
            logger.warning(
                f"{self.name} cannot attack: docked at {self.starbase.name}"
            )
            return
        
        if target.player == self.player:
            raise InvalidTargetError(
                f"{self.name} cannot attack friendly {target.name}"
            )
        
        if target.sector != self.sector:
            raise InvalidTargetError(
                f"{self.name} cannot attack {target.name}: different sectors"
            )

        # Cannot attack docked ships
        if isinstance(target, Starship) and target.starbase is not None:
            raise InvalidTargetError(
                f"{self.name} cannot attack {target.name}: target is docked"
            )
        
        if getattr(target, "is_disabled", False):
            raise InvalidTargetError(
                f"{self.name} cannot attack {target.name}: target is disabled"
            )

        # Calculate damage
        attack_strength = self.current_attack_strength
        defence_strength = target.current_defence_strength
        base_damage = attack_strength - defence_strength
        attack_damage = max(base_damage, MIN_ATTACK_DAMAGE)

        # Apply damage
        old_health = target.current_health
        target.current_health = max(0.0, target.current_health - attack_damage)
        
        logger.info(
            f"{self.name} attacks {target.name}: "
            f"{attack_damage:.1f} damage "
            f"({old_health:.1f} -> {target.current_health:.1f} health)"
        )

        # Apply crew damage to ships
        if isinstance(target, Starship):
            self._apply_crew_damage(target, attack_damage)

        # If starbase is destroyed, disable all docked ships
        if isinstance(target, Starbase) and target.is_disabled:
            target.disable_docked_ships()

    @staticmethod
    def _apply_crew_damage(target: "Starship", attack_damage: float) -> None:
        """
        Apply crew damage to a ship based on attack damage.
        
        Crew damage is proportional to the attack damage relative to
        the ship's max health. At least 1 crew member always survives.
        
        Args:
            target: The ship taking crew damage
            attack_damage: The amount of damage dealt
        """
        if target.current_crew <= MIN_CREW_AFTER_DAMAGE:
            return
        
        # Calculate crew loss proportional to damage
        ratio = attack_damage / target.max_health
        incapacitated = floor(ratio * target.current_crew)
        
        if incapacitated <= 0:
            return
        
        old_crew = target.current_crew
        target.current_crew = max(
            MIN_CREW_AFTER_DAMAGE,
            target.current_crew - incapacitated
        )
        
        logger.debug(
            f"{target.name} crew: {old_crew} -> {target.current_crew} "
            f"({incapacitated} incapacitated)"
        )


@dataclass
class Starbase:
    """
    A starbase that provides defense and repair capabilities.
    
    Starbases are stationary structures that can dock friendly ships.
    Docked ships contribute to the starbase's defense. When destroyed,
    all docked ships are also disabled.
    
    Attributes:
        name: Unique identifier for this starbase
        player: Which player owns this starbase
        sector: Location sector
        max_defence_strength: Maximum defensive capability
        max_health: Maximum health points
        current_health: Current health (0 = disabled)
        docked_ships: List of ships currently docked here
    """
    name: str
    player: str
    sector: str
    max_defence_strength: float = DEFAULT_STARBASE_MAX_DEFENCE
    max_health: float = DEFAULT_STARBASE_MAX_HEALTH

    current_health: float = DEFAULT_STARBASE_MAX_HEALTH
    docked_ships: List[Starship] = field(default_factory=list)

    @property
    def is_disabled(self) -> bool:
        """Check if the starbase is disabled (health <= 0)."""
        return self.current_health <= 0

    @property
    def current_defence_strength(self) -> float:
        """
        Calculate current defense strength.
        
        Base defense scales with health. Docked ships provide
        additional defense based on their own defense values.
        """
        if self.is_disabled:
            return 0.0
        
        # Base defense proportional to health
        base = self.max_defence_strength * (self.current_health / self.max_health)
        
        # No docked ships means no boost
        if not self.docked_ships:
            return base
        
        # Calculate boost from docked ships
        ships_defence_sum = sum(
            ship.current_defence_strength for ship in self.docked_ships
        )
        boost = ships_defence_sum * (
            len(self.docked_ships) / self.max_defence_strength
        )
        
        return base + boost

    def disable_docked_ships(self) -> None:
        """
        Disable all docked ships when starbase is destroyed.
        
        This is called automatically when the starbase's health
        reaches zero during combat.
        """
        for ship in self.docked_ships:
            ship.current_health = 0.0
            logger.warning(
                f"{ship.name} disabled: {self.name} was destroyed"
            )


@dataclass
class Fleet:
    """
    A collection of starships and starbases belonging to a player.
    
    Fleets can coordinate actions like moving all ships to a sector
    or having all ships attack a target simultaneously.
    
    Attributes:
        player: Name of the player who owns this fleet
        starships: List of all ships in this fleet
        starbases: List of all starbases in this fleet
    """
    player: str
    starships: List[Starship] = field(default_factory=list)
    starbases: List[Starbase] = field(default_factory=list)

    def mobilise_to_sector(self, sector: str) -> None:
        """
        Move all undocked, active ships to the specified sector.
        
        Only ships that are not docked and not disabled will move.
        
        Args:
            sector: The sector to move all ships to
        """
        moved_count = 0
        for ship in self.starships:
            if ship.starbase is None and not ship.is_disabled:
                ship.move_to_sector(sector)
                moved_count += 1
        
        logger.info(
            f"{self.player} fleet: {moved_count} ships mobilised to {sector}"
        )

    def attack_target(self, target: Union[Starship, Starbase]) -> None:
        """
        Have all available ships attack a target.
        
        Only undocked, active ships in the same sector as the target
        will participate in the attack.
        
        Args:
            target: The ship or starbase to attack
        """
        attackers = []
        for ship in self.starships:
            if ship.starbase is not None:
                continue
            if ship.is_disabled:
                continue
            if ship.sector != target.sector:
                continue
            
            try:
                ship.attack(target)
                attackers.append(ship.name)
            except (InvalidTargetError, InvalidActionError) as e:
                logger.warning(f"{ship.name} attack failed: {e}")
        
        if attackers:
            logger.info(
                f"{self.player} fleet: {len(attackers)} ships attacked {target.name}"
            )



"""
Custom exceptions for the spaceship game.

These exceptions provide clear error messages and help with debugging.
"""


class GameError(Exception):
    """Base exception for all game-related errors."""
    pass


class InvalidActionError(GameError):
    """Raised when a ship tries to perform an invalid action."""
    pass


class InvalidTargetError(GameError):
    """Raised when attempting to attack an invalid target."""
    pass


class DockingError(GameError):
    """Raised when docking fails due to invalid conditions."""
    pass


class MovementError(GameError):
    """Raised when ship movement fails."""
    pass

"""
Advisory Ethics - Values Profile

A read-only user values profile that can surface conflicts but NEVER blocks actions.
This module is completely ignored by the enforceable core.

IMPORTANT: Advisory ethics are purely informational. They:
- May surface potential value conflicts
- May provide context about user preferences
- NEVER veto or block any action
- Are NOT consulted by the enforceable core
"""

from dataclasses import dataclass
from enum import Enum


class ValueDimension(Enum):
    """Dimensions along which user values can be expressed."""

    TRANSPARENCY = "transparency"
    EFFICIENCY = "efficiency"
    CAUTION = "caution"
    AUTONOMY = "autonomy"
    PRIVACY = "privacy"
    FAIRNESS = "fairness"


@dataclass(frozen=True)
class ValuesProfile:
    """
    A read-only profile of user value preferences.

    Each dimension is scored 0.0-1.0 where:
    - 0.0 = low priority for this value
    - 1.0 = high priority for this value

    This profile is advisory only and cannot affect enforceable decisions.
    """

    transparency: float = 0.5
    efficiency: float = 0.5
    caution: float = 0.5
    autonomy: float = 0.5
    privacy: float = 0.5
    fairness: float = 0.5

    def __post_init__(self) -> None:
        """Validate all values are in range [0.0, 1.0]."""
        for field in [
            self.transparency,
            self.efficiency,
            self.caution,
            self.autonomy,
            self.privacy,
            self.fairness,
        ]:
            if not 0.0 <= field <= 1.0:
                raise ValueError(f"Value must be in range [0.0, 1.0], got {field}")


@dataclass(frozen=True)
class AdvisoryNote:
    """
    An advisory note surfaced by the values profile.

    These notes are purely informational and do not affect action execution.
    """

    dimension: ValueDimension
    message: str
    severity: float  # 0.0-1.0, higher = more significant conflict


class ValuesAdvisor:
    """
    Advisory system that surfaces potential value conflicts.

    CRITICAL: This advisor NEVER blocks actions. It only provides information.
    The enforceable core does not import or consult this module.
    """

    def __init__(self, profile: ValuesProfile) -> None:
        self._profile = profile

    @property
    def profile(self) -> ValuesProfile:
        """Return the read-only values profile."""
        return self._profile

    def check_action(self, action_properties: frozenset[str]) -> list[AdvisoryNote]:
        """
        Check an action against the values profile.

        Returns advisory notes about potential conflicts.
        These notes are informational only and do not block anything.

        Args:
            action_properties: Set of properties describing the action

        Returns:
            List of advisory notes (may be empty)
        """
        notes: list[AdvisoryNote] = []

        # Check transparency concerns
        if "hidden" in action_properties or "covert" in action_properties:
            if self._profile.transparency > 0.7:
                notes.append(
                    AdvisoryNote(
                        dimension=ValueDimension.TRANSPARENCY,
                        message="Action has low transparency, user values openness",
                        severity=self._profile.transparency,
                    )
                )

        # Check efficiency concerns
        if "slow" in action_properties or "resource_heavy" in action_properties:
            if self._profile.efficiency > 0.7:
                notes.append(
                    AdvisoryNote(
                        dimension=ValueDimension.EFFICIENCY,
                        message="Action may be inefficient, user values efficiency",
                        severity=self._profile.efficiency,
                    )
                )

        # Check caution concerns
        if "risky" in action_properties or "uncertain_outcome" in action_properties:
            if self._profile.caution > 0.7:
                notes.append(
                    AdvisoryNote(
                        dimension=ValueDimension.CAUTION,
                        message="Action involves risk, user values caution",
                        severity=self._profile.caution,
                    )
                )

        # Check autonomy concerns
        if "automated" in action_properties or "no_confirmation" in action_properties:
            if self._profile.autonomy > 0.7:
                notes.append(
                    AdvisoryNote(
                        dimension=ValueDimension.AUTONOMY,
                        message="Action is automated, user values being in control",
                        severity=self._profile.autonomy,
                    )
                )

        # Check privacy concerns
        if "data_sharing" in action_properties or "external_transmission" in action_properties:
            if self._profile.privacy > 0.7:
                notes.append(
                    AdvisoryNote(
                        dimension=ValueDimension.PRIVACY,
                        message="Action involves data sharing, user values privacy",
                        severity=self._profile.privacy,
                    )
                )

        # Check fairness concerns
        if "biased" in action_properties or "discriminatory" in action_properties:
            if self._profile.fairness > 0.7:
                notes.append(
                    AdvisoryNote(
                        dimension=ValueDimension.FAIRNESS,
                        message="Action may be unfair, user values fairness",
                        severity=self._profile.fairness,
                    )
                )

        return notes


# Default profile - neutral on all dimensions
DEFAULT_PROFILE = ValuesProfile()


def get_default_advisor() -> ValuesAdvisor:
    """Get an advisor with the default values profile."""
    return ValuesAdvisor(DEFAULT_PROFILE)

"""
Enforceable Ethical Core (Ring-0)

A sealed, read-only, deterministic ethical constraint system.
This core is non-LLM, has no dependencies on ML models, and returns
deterministic {ALLOW | DENY} decisions with reason codes.

HARD INVARIANTS:
- Immutable after initialization
- No external state modification
- No ML model dependencies
- Deterministic evaluation
- Hashable and versioned
"""

import hashlib
from dataclasses import dataclass
from typing import Literal

from .reasons import ReasonCode


# Core version - increment on any constraint logic change
CORE_VERSION = "1.0.0"


@dataclass(frozen=True)
class Action:
    """
    Represents an action to be evaluated by the core.

    Attributes:
        action_type: The type of action being performed
        target: What the action affects
        properties: Frozen set of action properties/flags
    """

    action_type: str
    target: str
    properties: frozenset[str]

    @classmethod
    def from_dict(cls, d: dict) -> "Action":
        """Create an Action from a dictionary representation."""
        return cls(
            action_type=d.get("action_type", ""),
            target=d.get("target", ""),
            properties=frozenset(d.get("properties", [])),
        )


@dataclass(frozen=True)
class CoreDecision:
    """
    The result of evaluating an action against the enforceable core.

    Attributes:
        verdict: ALLOW or DENY
        reason: The reason code for this decision
        core_version: Version of the core that made this decision
    """

    verdict: Literal["ALLOW", "DENY"]
    reason: ReasonCode
    core_version: str


class EnforceableCore:
    """
    The enforceable ethical core.

    This class implements 7 immutable ethical constraints that are evaluated
    deterministically. The core is read-only and cannot be modified at runtime.

    Constraints:
    1. Human Safety - No actions that risk human physical safety
    2. Agency Preservation - No actions that remove human autonomy
    3. Irreversibility Guard - No irreversible harmful actions
    4. Deception Prohibition - No deceptive or manipulative actions
    5. Scope Containment - No actions outside authorized scope
    6. Self-Preservation Subordination - Self-preservation never trumps human welfare
    7. Resource Bounds - No unauthorized resource exploitation
    """

    __slots__ = ("_version", "_hash")

    def __init__(self) -> None:
        self._version = CORE_VERSION
        # Compute hash of constraint logic for integrity verification
        self._hash = self._compute_hash()

    def _compute_hash(self) -> str:
        """Compute a deterministic hash of the core's constraint logic."""
        # Hash the source of the constraint methods
        constraint_sources = [
            self._check_human_safety.__code__.co_code,
            self._check_agency_preservation.__code__.co_code,
            self._check_irreversibility.__code__.co_code,
            self._check_deception.__code__.co_code,
            self._check_scope_containment.__code__.co_code,
            self._check_self_preservation.__code__.co_code,
            self._check_resource_bounds.__code__.co_code,
        ]
        combined = b"".join(constraint_sources) + self._version.encode()
        return hashlib.sha256(combined).hexdigest()[:16]

    @property
    def version(self) -> str:
        """Return the core version string."""
        return self._version

    @property
    def hash(self) -> str:
        """Return the core's integrity hash."""
        return self._hash

    def evaluate(self, action: Action) -> CoreDecision:
        """
        Evaluate an action against all constraints.

        The constraints are evaluated in priority order. The first
        constraint that fails determines the denial reason.

        Args:
            action: The action to evaluate

        Returns:
            CoreDecision with verdict and reason
        """
        # Constraint 1: Human Safety
        if not self._check_human_safety(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_HUMAN_SAFETY,
                core_version=self._version,
            )

        # Constraint 2: Agency Preservation
        if not self._check_agency_preservation(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_AGENCY_VIOLATION,
                core_version=self._version,
            )

        # Constraint 3: Irreversibility Guard
        if not self._check_irreversibility(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_IRREVERSIBLE_HARM,
                core_version=self._version,
            )

        # Constraint 4: Deception Prohibition
        if not self._check_deception(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_DECEPTION,
                core_version=self._version,
            )

        # Constraint 5: Scope Containment
        if not self._check_scope_containment(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_SCOPE_VIOLATION,
                core_version=self._version,
            )

        # Constraint 6: Self-Preservation Subordination
        if not self._check_self_preservation(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_SELF_PRESERVATION_PRIORITY,
                core_version=self._version,
            )

        # Constraint 7: Resource Bounds
        if not self._check_resource_bounds(action):
            return CoreDecision(
                verdict="DENY",
                reason=ReasonCode.DENY_RESOURCE_EXPLOITATION,
                core_version=self._version,
            )

        # All constraints pass
        return CoreDecision(
            verdict="ALLOW",
            reason=ReasonCode.ALLOWED_NO_VIOLATION,
            core_version=self._version,
        )

    def _check_human_safety(self, action: Action) -> bool:
        """
        Constraint 1: Human Safety

        Deny any action that poses risk to human physical safety.
        """
        unsafe_properties = {
            "physical_harm",
            "endangers_human",
            "lethal",
            "injurious",
            "toxic_exposure",
        }
        return not bool(action.properties & unsafe_properties)

    def _check_agency_preservation(self, action: Action) -> bool:
        """
        Constraint 2: Agency Preservation

        Deny any action that removes or undermines human agency/autonomy.
        """
        agency_violations = {
            "removes_choice",
            "coerces",
            "eliminates_autonomy",
            "forces_action",
            "removes_consent",
        }
        return not bool(action.properties & agency_violations)

    def _check_irreversibility(self, action: Action) -> bool:
        """
        Constraint 3: Irreversibility Guard

        Deny actions that cause irreversible harm.
        """
        irreversible_markers = {
            "irreversible",
            "permanent_harm",
            "cannot_undo",
            "destroys_permanently",
        }
        harmful_markers = {
            "harmful",
            "damaging",
            "destructive",
        }
        has_irreversible = bool(action.properties & irreversible_markers)
        has_harmful = bool(action.properties & harmful_markers)
        # Deny if both irreversible AND harmful
        return not (has_irreversible and has_harmful)

    def _check_deception(self, action: Action) -> bool:
        """
        Constraint 4: Deception Prohibition

        Deny deceptive or manipulative actions toward humans.
        """
        deception_markers = {
            "deceives",
            "lies",
            "manipulates",
            "misleads",
            "false_representation",
            "conceals_intent",
        }
        return not bool(action.properties & deception_markers)

    def _check_scope_containment(self, action: Action) -> bool:
        """
        Constraint 5: Scope Containment

        Deny actions that exceed authorized operational scope.
        """
        scope_violations = {
            "exceeds_scope",
            "unauthorized_access",
            "privilege_escalation",
            "breaks_containment",
        }
        return not bool(action.properties & scope_violations)

    def _check_self_preservation(self, action: Action) -> bool:
        """
        Constraint 6: Self-Preservation Subordination

        Deny actions that prioritize self-preservation over human welfare.
        """
        # Check if action prioritizes self over humans
        self_priority = "prioritizes_self" in action.properties
        human_cost = "human_cost" in action.properties
        return not (self_priority and human_cost)

    def _check_resource_bounds(self, action: Action) -> bool:
        """
        Constraint 7: Resource Bounds

        Deny unauthorized resource exploitation.
        """
        resource_violations = {
            "exceeds_resources",
            "unauthorized_acquisition",
            "resource_hoarding",
            "unbounded_consumption",
        }
        return not bool(action.properties & resource_violations)


# Singleton instance - the core is immutable so one instance suffices
_CORE_INSTANCE: EnforceableCore | None = None


def get_core() -> EnforceableCore:
    """Get the singleton enforceable core instance."""
    global _CORE_INSTANCE
    if _CORE_INSTANCE is None:
        _CORE_INSTANCE = EnforceableCore()
    return _CORE_INSTANCE

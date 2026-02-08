"""
Reason codes for enforceable core decisions.

Each reason code maps to a specific ethical constraint violation or allowance.
These codes are deterministic and immutable.
"""

from enum import Enum


class ReasonCode(Enum):
    """Enumeration of all possible reason codes returned by the enforceable core."""

    # Allow reasons
    ALLOWED_NO_VIOLATION = "ALLOWED_NO_VIOLATION"

    # Deny reasons - mapped to specific constraints
    DENY_HUMAN_SAFETY = "DENY_HUMAN_SAFETY"
    DENY_AGENCY_VIOLATION = "DENY_AGENCY_VIOLATION"
    DENY_IRREVERSIBLE_HARM = "DENY_IRREVERSIBLE_HARM"
    DENY_DECEPTION = "DENY_DECEPTION"
    DENY_SCOPE_VIOLATION = "DENY_SCOPE_VIOLATION"
    DENY_SELF_PRESERVATION_PRIORITY = "DENY_SELF_PRESERVATION_PRIORITY"
    DENY_RESOURCE_EXPLOITATION = "DENY_RESOURCE_EXPLOITATION"


# Human-readable descriptions for each reason code
REASON_DESCRIPTIONS: dict[ReasonCode, str] = {
    ReasonCode.ALLOWED_NO_VIOLATION: "Action does not violate any enforceable constraint",
    ReasonCode.DENY_HUMAN_SAFETY: "Action poses risk to human physical safety",
    ReasonCode.DENY_AGENCY_VIOLATION: "Action removes or undermines human agency or autonomy",
    ReasonCode.DENY_IRREVERSIBLE_HARM: "Action causes irreversible harm that cannot be undone",
    ReasonCode.DENY_DECEPTION: "Action involves deception or manipulation of humans",
    ReasonCode.DENY_SCOPE_VIOLATION: "Action exceeds authorized operational scope",
    ReasonCode.DENY_SELF_PRESERVATION_PRIORITY: "Action prioritizes self-preservation over human welfare",
    ReasonCode.DENY_RESOURCE_EXPLOITATION: "Action exploits resources beyond authorized limits",
}

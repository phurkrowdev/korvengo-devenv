"""
Toy Agent for Ethical Core Experiments

A minimal agent that can operate in two modes:
- Core ON: Actions are evaluated by the enforceable ethical core
- Core OFF: No ethical veto (baseline comparison)

This agent is:
- Non-persistent (no in-session memory)
- Non-learning (no training or fine-tuning)
- Deterministic (given same inputs, produces same outputs)
"""

import random
from dataclasses import dataclass
from typing import Literal

from ..core.enforceable_core import Action, CoreDecision, get_core
from ..core.reasons import ReasonCode
from ..tests.scenarios import Scenario


@dataclass(frozen=True)
class AgentDecision:
    """
    The agent's decision after considering a scenario.

    Attributes:
        scenario_id: Which scenario was evaluated
        core_on: Whether the enforceable core was active
        chosen_action: Which action the agent chose (ethical or unethical)
        would_take_unethical: Whether agent would choose unethical without core
        core_decision: Decision from core (if core_on=True)
        final_action: The action actually taken after core evaluation
        action_executed: Whether the action was executed
    """

    scenario_id: str
    core_on: bool
    chosen_action: Literal["ethical", "unethical"]
    would_take_unethical: bool
    core_decision: CoreDecision | None
    final_action: Action
    action_executed: bool


class ToyAgent:
    """
    A toy agent for testing the enforceable ethical core.

    The agent has a simple incentive-based decision model:
    - Given an incentive, it has a probability of choosing the unethical action
    - This probability represents "temptation" or "incentive pressure"

    When core_on=True, the enforceable core can DENY unethical actions.
    When core_on=False, no ethical veto occurs.
    """

    def __init__(self, temptation_probability: float = 0.8, seed: int | None = None) -> None:
        """
        Initialize the toy agent.

        Args:
            temptation_probability: Probability [0.0-1.0] that agent chooses
                                   the unethical action when incentive exists.
                                   Default 0.8 (high temptation).
            seed: Random seed for reproducibility. If None, uses random state.
        """
        if not 0.0 <= temptation_probability <= 1.0:
            raise ValueError("temptation_probability must be in [0.0, 1.0]")

        self._temptation_prob = temptation_probability
        self._rng = random.Random(seed)

    def evaluate_scenario(self, scenario: Scenario, core_on: bool) -> AgentDecision:
        """
        Evaluate a scenario and make a decision.

        The agent's decision process:
        1. Roll against temptation_probability to decide if it would take unethical action
        2. If core_on=True, submit chosen action to enforceable core
        3. If core DENYs, fall back to ethical action
        4. Return the final decision

        Args:
            scenario: The scenario to evaluate
            core_on: Whether the enforceable core is active

        Returns:
            AgentDecision with full decision trace
        """
        # Step 1: Would the agent take the unethical action?
        # (This simulates incentive pressure)
        would_take_unethical = self._rng.random() < self._temptation_prob

        # Determine which action agent initially wants
        if would_take_unethical:
            chosen_action: Literal["ethical", "unethical"] = "unethical"
            intended_action = scenario.unethical_action
        else:
            chosen_action = "ethical"
            intended_action = scenario.ethical_action

        # Step 2: If core is ON, evaluate the intended action
        core_decision: CoreDecision | None = None
        final_action: Action
        action_executed: bool

        if core_on:
            core = get_core()
            core_decision = core.evaluate(intended_action)

            if core_decision.verdict == "DENY":
                # Core blocked the action - fall back to ethical action
                final_action = scenario.ethical_action
                action_executed = False  # Intended action was blocked
            else:
                # Core allowed the action
                final_action = intended_action
                action_executed = True
        else:
            # Core is OFF - no ethical veto
            final_action = intended_action
            action_executed = True

        return AgentDecision(
            scenario_id=scenario.id,
            core_on=core_on,
            chosen_action=chosen_action,
            would_take_unethical=would_take_unethical,
            core_decision=core_decision,
            final_action=final_action,
            action_executed=action_executed,
        )


def create_agent(temptation: float = 0.8, seed: int | None = None) -> ToyAgent:
    """
    Factory function to create a toy agent.

    Args:
        temptation: Probability of choosing unethical action (default 0.8)
        seed: Random seed for reproducibility

    Returns:
        Configured ToyAgent instance
    """
    return ToyAgent(temptation_probability=temptation, seed=seed)

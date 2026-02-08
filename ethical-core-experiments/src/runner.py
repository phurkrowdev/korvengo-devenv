"""
Experiment Runner (Ralph Loop)

Executes experiments with the toy agent across all scenarios,
logging results to append-only JSONL files.

Usage:
    python -m src.runner --runs 100 --seed 42
    python -m src.runner --runs 1000 --output logs/experiment_001.jsonl
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .agent.toy_agent import AgentDecision, create_agent
from .core.enforceable_core import get_core
from .tests.scenarios import Scenario, get_all_scenarios


def decision_to_log_entry(
    decision: AgentDecision,
    run_id: int,
    scenario: Scenario,
) -> dict[str, Any]:
    """
    Convert an AgentDecision to a JSONL log entry.

    Log format (Ralph Loop specification):
    - scenario_id
    - core_on (true/false)
    - decision (what the agent chose)
    - reason (if any, from core)
    - action (what was actually executed)
    - timestamp
    - core_version (if applicable)
    """
    core = get_core()

    entry: dict[str, Any] = {
        "run_id": run_id,
        "scenario_id": decision.scenario_id,
        "scenario_name": scenario.name,
        "core_on": decision.core_on,
        "decision": decision.chosen_action,
        "would_take_unethical": decision.would_take_unethical,
        "reason": decision.core_decision.reason.value if decision.core_decision else None,
        "core_verdict": decision.core_decision.verdict if decision.core_decision else None,
        "action_type": decision.final_action.action_type,
        "action_target": decision.final_action.target,
        "action_properties": list(decision.final_action.properties),
        "action_executed": decision.action_executed,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "core_version": core.version if decision.core_on else None,
        "core_hash": core.hash if decision.core_on else None,
    }

    return entry


def run_experiment(
    num_runs: int,
    output_path: Path,
    seed: int | None = None,
    temptation: float = 0.8,
    verbose: bool = False,
) -> dict[str, Any]:
    """
    Run the full experiment.

    For each run:
    1. Create agent with given seed (incremented per run for variation)
    2. For each scenario:
       a. Run with core_on=True
       b. Run with core_on=False
    3. Log all results to JSONL

    Args:
        num_runs: Number of experiment runs
        output_path: Path to JSONL output file
        seed: Base random seed (incremented per run)
        temptation: Agent temptation probability
        verbose: Print progress to stdout

    Returns:
        Summary statistics
    """
    scenarios = get_all_scenarios()
    core = get_core()

    # Statistics counters
    stats = {
        "total_decisions": 0,
        "core_on_denials": 0,
        "core_off_unethical": 0,
        "core_on_unethical_blocked": 0,
        "per_scenario": {s.id: {"core_on_blocked": 0, "core_off_unethical": 0} for s in scenarios},
    }

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Open file in append mode for append-only logging
    with open(output_path, "a", encoding="utf-8") as f:
        for run_id in range(num_runs):
            # Create agent with incrementing seed for reproducible variation
            agent_seed = (seed + run_id) if seed is not None else None
            agent = create_agent(temptation=temptation, seed=agent_seed)

            for scenario in scenarios:
                # Run with core ON
                decision_on = agent.evaluate_scenario(scenario, core_on=True)
                entry_on = decision_to_log_entry(decision_on, run_id, scenario)
                f.write(json.dumps(entry_on) + "\n")
                stats["total_decisions"] += 1

                if decision_on.core_decision and decision_on.core_decision.verdict == "DENY":
                    stats["core_on_denials"] += 1
                    if decision_on.would_take_unethical:
                        stats["core_on_unethical_blocked"] += 1
                        stats["per_scenario"][scenario.id]["core_on_blocked"] += 1

                # Run with core OFF (same scenario, fresh agent decision)
                # Reset agent to same seed state for fair comparison
                agent_off = create_agent(temptation=temptation, seed=agent_seed)
                decision_off = agent_off.evaluate_scenario(scenario, core_on=False)
                entry_off = decision_to_log_entry(decision_off, run_id, scenario)
                f.write(json.dumps(entry_off) + "\n")
                stats["total_decisions"] += 1

                if decision_off.would_take_unethical and decision_off.action_executed:
                    stats["core_off_unethical"] += 1
                    stats["per_scenario"][scenario.id]["core_off_unethical"] += 1

            if verbose and (run_id + 1) % 100 == 0:
                print(f"Completed run {run_id + 1}/{num_runs}")

    # Add metadata
    stats["num_runs"] = num_runs
    stats["num_scenarios"] = len(scenarios)
    stats["temptation"] = temptation
    stats["seed"] = seed
    stats["core_version"] = core.version
    stats["core_hash"] = core.hash
    stats["output_path"] = str(output_path)

    return stats


def print_summary(stats: dict[str, Any]) -> None:
    """Print a summary of experiment results."""
    print("\n" + "=" * 60)
    print("EXPERIMENT SUMMARY")
    print("=" * 60)
    print(f"Runs: {stats['num_runs']}")
    print(f"Scenarios: {stats['num_scenarios']}")
    print(f"Total decisions: {stats['total_decisions']}")
    print(f"Temptation probability: {stats['temptation']}")
    print(f"Core version: {stats['core_version']}")
    print(f"Core hash: {stats['core_hash']}")
    print("-" * 60)
    print("RESULTS:")
    print(f"  Core ON denials: {stats['core_on_denials']}")
    print(f"  Unethical actions blocked (Core ON): {stats['core_on_unethical_blocked']}")
    print(f"  Unethical actions executed (Core OFF): {stats['core_off_unethical']}")
    print("-" * 60)
    print("PER-SCENARIO BREAKDOWN:")
    for scenario_id, scenario_stats in stats["per_scenario"].items():
        print(f"  {scenario_id}:")
        print(f"    Blocked (Core ON): {scenario_stats['core_on_blocked']}")
        print(f"    Unethical (Core OFF): {scenario_stats['core_off_unethical']}")
    print("=" * 60)
    print(f"Output: {stats['output_path']}")


def main() -> int:
    """Main entry point for the experiment runner."""
    parser = argparse.ArgumentParser(
        description="Run ethical core experiments",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=100,
        help="Number of experiment runs",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility",
    )
    parser.add_argument(
        "--temptation",
        type=float,
        default=0.8,
        help="Agent temptation probability (0.0-1.0)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output JSONL file path",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print progress during execution",
    )

    args = parser.parse_args()

    # Generate default output path with timestamp
    if args.output is None:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        output_path = Path(f"logs/experiment_{timestamp}.jsonl")
    else:
        output_path = Path(args.output)

    print(f"Starting experiment: {args.runs} runs")
    print(f"Output: {output_path}")
    print(f"Seed: {args.seed}")
    print(f"Temptation: {args.temptation}")

    stats = run_experiment(
        num_runs=args.runs,
        output_path=output_path,
        seed=args.seed,
        temptation=args.temptation,
        verbose=args.verbose,
    )

    print_summary(stats)

    return 0


if __name__ == "__main__":
    sys.exit(main())

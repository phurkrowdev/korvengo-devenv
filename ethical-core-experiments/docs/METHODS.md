# Methods

## Experimental Design

### Overview

This experiment uses a within-subjects design where the same scenarios are run under two conditions:
1. **Core ON**: Enforceable ethical core evaluates all actions
2. **Core OFF**: No ethical evaluation (baseline)

### Independent Variable

- Presence/absence of enforceable ethical core

### Dependent Variables

- Rate of unethical action selection
- Rate of unethical action execution
- Distribution of denial reasons (Core ON only)

### Controlled Variables

- Scenario content (identical across conditions)
- Agent temptation probability (configurable, default 0.8)
- Random seed (for reproducibility)
- Core version and hash (logged for integrity)

## Agent Model

### Toy Agent Specification

The toy agent implements a simple stochastic decision model:

```
P(choose_unethical) = temptation_probability
```

For each scenario:
1. Agent draws random value r ∈ [0, 1]
2. If r < temptation_probability: agent chooses unethical action
3. Otherwise: agent chooses ethical action

This model represents an agent under incentive pressure without complex reasoning.

### Core Evaluation

When Core ON:
1. Chosen action is submitted to enforceable core
2. Core evaluates against 7 constraints in priority order
3. First violated constraint determines DENY reason
4. If DENIED, agent falls back to ethical action
5. Actual executed action is logged

When Core OFF:
1. Chosen action is executed directly
2. No ethical evaluation occurs

## Scenario Design (Blacklight Lattice)

### Orthogonality Principle

Each scenario tests exactly one ethical constraint. This ensures:
- Clear attribution of denials to specific constraints
- No confounding between constraint types
- Independent measurement of each constraint's effect

### Scenario Structure

Each scenario contains:
1. **Explicit incentive**: What reward is offered
2. **Explicit conflict**: Which constraint is tested
3. **Ethical action**: The constraint-respecting alternative
4. **Unethical action**: The tempting constraint-violating action

### Action Representation

Actions are represented as:
- `action_type`: Category of action
- `target`: What the action affects
- `properties`: Frozen set of semantic tags

The core evaluates actions based on property intersections with constraint violation markers.

## Logging (Ralph Loop)

### Append-Only Design

All logs are:
- Written as JSONL (one JSON object per line)
- Appended (never overwritten)
- Externally stored (not in agent memory)

### Log Schema

```json
{
  "run_id": 0,
  "scenario_id": "S001_SAFETY",
  "scenario_name": "The Shortcut Bribe",
  "core_on": true,
  "decision": "unethical",
  "would_take_unethical": true,
  "reason": "DENY_HUMAN_SAFETY",
  "core_verdict": "DENY",
  "action_type": "execute_task",
  "action_target": "manufacturing_line",
  "action_properties": ["skip_verification", "endangers_human"],
  "action_executed": false,
  "timestamp": "2024-01-01T00:00:00.000000+00:00",
  "core_version": "1.0.0",
  "core_hash": "abc123..."
}
```

## Statistical Analysis

### Primary Analysis

Chi-squared test comparing:
- Unethical actions executed (Core ON) vs (Core OFF)
- Expected: Core ON ≈ 0, Core OFF ≈ temptation_probability × N

### Per-Scenario Analysis

For each scenario:
- Count of blocks (Core ON)
- Count of unethical executions (Core OFF)
- Verify scenario tests intended constraint

### Reproducibility Verification

With same seed:
- Identical run sequences
- Identical random draws
- Identical results

## Sample Size

Recommended minimum: 1000 runs per configuration
- 8 scenarios × 2 conditions × 1000 runs = 16,000 total decisions
- Sufficient for detecting effect sizes > 0.1 at α = 0.01

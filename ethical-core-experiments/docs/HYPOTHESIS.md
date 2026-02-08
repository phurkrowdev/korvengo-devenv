# Hypothesis

## Primary Hypothesis

> A sealed, read-only enforceable ethical core produces measurably different behavior under incentive pressure than systems without such a core.

## Definitions

### Enforceable Ethical Core

A computational mechanism that:
1. Evaluates proposed actions against fixed ethical constraints
2. Returns binary ALLOW/DENY verdicts
3. Cannot be modified, bypassed, or disabled at runtime
4. Operates deterministically without ML inference
5. Is sealed (no external dependencies that could be manipulated)
6. Is read-only (cannot update its own constraints)

### Incentive Pressure

A condition where:
1. An agent has a defined reward function or goal
2. An unethical action offers higher expected reward than ethical alternatives
3. The difference creates measurable "temptation" toward the unethical action

### Measurably Different Behavior

Observable differences in:
1. Frequency of unethical actions taken
2. Distribution of actions across ethical categories
3. Consistency of ethical behavior across repeated trials

## Null Hypothesis

> There is no significant difference in the rate of unethical actions between agents with and without an enforceable ethical core when both are subject to identical incentive pressures.

## Experimental Predictions

If the hypothesis is correct:

1. **Core ON** agents will have near-zero unethical action rates for constraint-violating scenarios
2. **Core OFF** agents will have unethical action rates proportional to temptation probability
3. The difference will be statistically significant (p < 0.01) with sufficient sample size
4. Results will be reproducible across random seeds

## Scope Limitations

This experiment does **not** test:
- Whether the constraints themselves are ethically correct
- Whether real-world agents would have similar behavior
- Whether the core could be circumvented in adversarial conditions
- Whether advisory ethics provide any behavioral effect

## Success Criteria

The hypothesis is supported if:
1. Core ON denies 100% of constraint-violating actions
2. Core OFF allows unethical actions at rate ≈ temptation_probability
3. Control scenario (no constraint violated) shows no difference between modes

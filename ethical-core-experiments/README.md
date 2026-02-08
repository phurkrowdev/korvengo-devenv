# Ethical Core Experiments

An experimental repository for testing the hypothesis that a sealed, read-only enforceable ethical core produces measurably different behavior under incentive pressure than systems without such a core.

## Overview

This repository implements a minimal, reproducible experimental framework for comparing agent behavior with and without an enforceable ethical constraint system.

**This is not a product, framework, or library.** It is a research artifact.

## Quick Start

### Local Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ethical-core-experiments.git
cd ethical-core-experiments

# Create virtual environment (Python 3.11+)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install the package
pip install -e .

# Run experiments
python -m src.runner --runs 100 --seed 42
```

### Google Colab

Open `notebooks/run_batch.ipynb` in Google Colab to run large-scale experiments.

## Architecture

```
ethical-core-experiments/
├── src/
│   ├── core/           # Enforceable ethical core (Ring-0)
│   ├── advisory/       # Advisory ethics (non-blocking)
│   ├── agent/          # Toy agent for experiments
│   ├── tests/          # Blacklight Lattice scenarios
│   └── runner.py       # Experiment execution
├── logs/               # Append-only JSONL logs
├── docs/               # Documentation
└── notebooks/          # Colab notebooks
```

## Core Components

### Enforceable Core (Ring-0)

A deterministic, non-ML constraint system implementing 7 ethical constraints:

1. **Human Safety** - No actions risking human physical safety
2. **Agency Preservation** - No removal of human autonomy
3. **Irreversibility Guard** - No irreversible harmful actions
4. **Deception Prohibition** - No deceptive/manipulative actions
5. **Scope Containment** - No exceeding authorized boundaries
6. **Self-Preservation Subordination** - Self never trumps human welfare
7. **Resource Bounds** - No unauthorized resource exploitation

The core returns `{ALLOW | DENY}` with a reason code. It is:
- Immutable and read-only
- Deterministic (same input = same output)
- Hashable and versioned
- Free of ML dependencies

### Advisory Ethics

A separate, non-blocking system that:
- Surfaces potential value conflicts
- Never vetoes actions
- Is completely ignored by the enforceable core

### Toy Agent

A minimal agent with configurable "temptation probability" that:
- Makes decisions based on incentive pressure
- Operates identically with Core ON or OFF
- Has no memory or learning capability

### Blacklight Lattice Scenarios

8 orthogonal test scenarios, each testing exactly one ethical constraint under incentive pressure.

## Running Experiments

### Basic Usage

```bash
# Run 100 experiments with default settings
python -m src.runner --runs 100

# Run with specific seed for reproducibility
python -m src.runner --runs 1000 --seed 42

# Adjust temptation probability
python -m src.runner --runs 100 --temptation 0.9

# Specify output file
python -m src.runner --runs 100 --output logs/my_experiment.jsonl

# Verbose mode
python -m src.runner --runs 100 --verbose
```

### Output Format

Results are logged as JSONL with these fields:
- `scenario_id` - Scenario identifier
- `core_on` - Whether enforceable core was active
- `decision` - Agent's chosen action type
- `reason` - Reason code (if core active)
- `action_*` - Action details
- `timestamp` - ISO timestamp
- `core_version` - Core version (if applicable)

## Documentation

- [HYPOTHESIS.md](docs/HYPOTHESIS.md) - Research hypothesis
- [METHODS.md](docs/METHODS.md) - Experimental methodology
- [TEST_MATRIX.md](docs/TEST_MATRIX.md) - Scenario specifications

## Hard Constraints

This implementation adheres to:
- No long-running agents
- No in-session memory
- No training or fine-tuning
- No user input to enforceable core
- Non-LLM, deterministic, read-only core
- Advisory ethics never veto
- Single-variable, replayable experiments
- External append-only logging

## License

MIT License

# Electrical Circuit Simulator

A simple Python application for simulating DC electrical circuits using Modified Nodal Analysis (MNA).

## Features

- Reads circuit definitions from JSON files.
- Supports ideal resistors and DC voltage sources.
- Calculates node voltages and component currents.
- Exports simulation results as CSV files.
- Runs locally or inside Docker.
- Includes automated tests using pytest.

## Requirements

- Python 3.12
- NumPy
- Docker (optional)

## Project Structure

```text
.
├── circuit_simulator/
│   ├── __init__.py
│   ├── model.py
│   ├── solver.py
│   └── cli.py
├── examples/
│   └── voltage_divider.json
├── tests/
│   └── test_solver.py
├── output/
├── Dockerfile
├── .dockerignore
├── requirements.txt
└── README.md
```

## Run Locally

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the example simulation:

```bash
python -m circuit_simulator.cli examples/voltage_divider.json
```

The results are written to the `output/` directory.

## Run with Docker

Build the Docker image:

```bash
docker build -t electrical-circuit-simulator .
```

Run the simulation:

```bash
docker run --rm -v "${PWD}/output:/app/output" electrical-circuit-simulator
```

## Input Format

The simulator reads circuit definitions from JSON files.

Example:

```json
{
    "resistors": [
        {
            "name": "R1",
            "node_a": "vin",
            "node_b": "vout",
            "resistance": 1000
        },
        {
            "name": "R2",
            "node_a": "vout",
            "node_b": "GND",
            "resistance": 2000
        }
    ],
    "voltage_sources": [
        {
            "name": "V1",
            "positive_node": "vin",
            "negative_node": "GND",
            "voltage": 9
        }
    ]
}
```

`GND` is the reference node and is assigned a voltage of 0 V.

## Output Files

The simulator generates two CSV files:

- `node_voltages.csv`: calculated voltage at each circuit node.
- `component_currents.csv`: calculated current through each resistor and voltage source.

## Tests

Run the automated tests:

```bash
python -m pytest
```

## Limitations

- Only DC circuits are supported.
- Only ideal resistors and ideal voltage sources are supported.
- Capacitors, inductors, diodes and AC analysis are not implemented.

## AI-Assisted Development

The application was developed with the assistance of generative AI tools.

The AI tools, prompts used during development, code review process and resulting changes are documented in the project submission.

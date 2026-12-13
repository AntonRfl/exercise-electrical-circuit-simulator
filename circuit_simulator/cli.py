
"""Command-line interface for the DC circuit simulator."""

import argparse
import csv
import json
from pathlib import Path

from circuit_simulator.model import Circuit, Resistor, VoltageSource
from circuit_simulator.solver import solve_circuit


def load_circuit(input_path: Path) -> Circuit:
    """Load a circuit definition from a JSON file."""

    try:
        with input_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        raise ValueError(f"Input file not found: {input_path}")
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON file: {error}") from error

    if not isinstance(data, dict):
        raise ValueError("The JSON root must be an object.")

    resistors_data = data.get("resistors", [])
    sources_data = data.get("voltage_sources", [])

    if not isinstance(resistors_data, list):
        raise ValueError("'resistors' must be a list.")

    if not isinstance(sources_data, list):
        raise ValueError("'voltage_sources' must be a list.")

    try:
        resistors = tuple(
            Resistor(
                name=item["name"],
                node_a=item["node_a"],
                node_b=item["node_b"],
                resistance=float(item["resistance"]),
            )
            for item in resistors_data
        )

        voltage_sources = tuple(
            VoltageSource(
                name=item["name"],
                positive_node=item["positive_node"],
                negative_node=item["negative_node"],
                voltage=float(item["voltage"]),
            )
            for item in sources_data
        )

        return Circuit(
            resistors=resistors,
            voltage_sources=voltage_sources,
        )

    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Invalid circuit definition: {error}") from error


def write_results(result, output_dir: Path) -> None:
    """Write simulation results to CSV files."""

    output_dir.mkdir(parents=True, exist_ok=True)

    voltage_file = output_dir / "node_voltages.csv"

    with voltage_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["node", "voltage_V"])

        for node, voltage in sorted(result.node_voltages.items()):
            writer.writerow([node, voltage])

    current_file = output_dir / "component_currents.csv"

    with current_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["component", "type", "current_A"])

        for name, current in sorted(result.resistor_currents.items()):
            writer.writerow([name, "resistor", current])

        for name, current in sorted(result.voltage_source_currents.items()):
            writer.writerow([name, "voltage_source", current])


def main() -> int:
    """Run the circuit simulator from the command line."""

    parser = argparse.ArgumentParser(
        description="Simulate a simple DC electrical circuit."
    )

    parser.add_argument(
        "input",
        type=Path,
        help="Path to the circuit JSON input file.",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output"),
        help="Directory for CSV result files (default: output).",
    )

    args = parser.parse_args()

    try:
        circuit = load_circuit(args.input)
        result = solve_circuit(circuit)
        write_results(result, args.output)

    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")

    print("Simulation completed successfully.")
    print(f"Results written to: {args.output.resolve()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

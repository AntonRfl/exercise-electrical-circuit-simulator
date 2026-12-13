
"""Modified Nodal Analysis (MNA) solver for DC electrical circuits."""

from dataclasses import dataclass

import numpy as np

from circuit_simulator.model import Circuit


GROUND = "GND"


@dataclass(frozen=True)
class SimulationResult:
    """Results of a DC circuit simulation."""

    node_voltages: dict[str, float]
    resistor_currents: dict[str, float]
    voltage_source_currents: dict[str, float]


def solve_circuit(circuit: Circuit) -> SimulationResult:
    """Solve a DC circuit using Modified Nodal Analysis."""

    # Collect all nodes except ground.
    all_nodes = {
        node
        for resistor in circuit.resistors
        for node in (resistor.node_a, resistor.node_b)
    }

    all_nodes.update({
        node
        for source in circuit.voltage_sources
        for node in (source.positive_node, source.negative_node)
    })

    all_nodes.discard(GROUND)
    nodes = sorted(all_nodes)

        # Check whether every node is connected to ground.
    adjacency = {node: set() for node in all_nodes}
    adjacency[GROUND] = set()

    for resistor in circuit.resistors:
        adjacency[resistor.node_a].add(resistor.node_b)
        adjacency[resistor.node_b].add(resistor.node_a)

    for source in circuit.voltage_sources:
        adjacency[source.positive_node].add(source.negative_node)
        adjacency[source.negative_node].add(source.positive_node)

    reachable = {GROUND}
    pending = [GROUND]

    while pending:
        current = pending.pop()
        for neighbor in adjacency[current]:
            if neighbor not in reachable:
                reachable.add(neighbor)
                pending.append(neighbor)

    unreachable = sorted(set(nodes) - reachable)

    if unreachable:
        raise ValueError(
            f"Circuit contains nodes not connected to ground: "
            f"{', '.join(unreachable)}"
        )

    node_indices = {node: index for index, node in enumerate(nodes)}

    node_count = len(nodes)
    source_count = len(circuit.voltage_sources)
    system_size = node_count + source_count

    if system_size == 0:
        raise ValueError("Circuit has no solvable nodes or voltage sources.")

    matrix = np.zeros((system_size, system_size), dtype=float)
    rhs = np.zeros(system_size, dtype=float)

    def node_index(node: str) -> int | None:
        """Return the matrix index of a node, or None for ground."""
        return node_indices.get(node)

    # Add resistor contributions to the conductance matrix.
    for resistor in circuit.resistors:
        conductance = 1.0 / resistor.resistance

        a = node_index(resistor.node_a)
        b = node_index(resistor.node_b)

        if a is not None:
            matrix[a, a] += conductance

        if b is not None:
            matrix[b, b] += conductance

        if a is not None and b is not None:
            matrix[a, b] -= conductance
            matrix[b, a] -= conductance

    # Add ideal voltage source contributions.
    for source_number, source in enumerate(circuit.voltage_sources):
        source_index = node_count + source_number

        positive = node_index(source.positive_node)
        negative = node_index(source.negative_node)

        if positive is not None:
            matrix[positive, source_index] += 1.0
            matrix[source_index, positive] += 1.0

        if negative is not None:
            matrix[negative, source_index] -= 1.0
            matrix[source_index, negative] -= 1.0

        rhs[source_index] = source.voltage

    # Solve the linear system.
    try:
        solution = np.linalg.solve(matrix, rhs)
    except np.linalg.LinAlgError as error:
        raise ValueError(
            "Circuit cannot be solved. Check for disconnected nodes "
            "or contradictory voltage sources."
        ) from error

    if not np.all(np.isfinite(solution)):
        raise ValueError("The solver produced non-finite results.")

    # Extract node voltages.
    node_voltages = {
        GROUND: 0.0,
        **{
            node: float(solution[index])
            for node, index in node_indices.items()
        },
    }

    # Calculate resistor currents using Ohm's law.
    resistor_currents = {}

    for resistor in circuit.resistors:
        voltage_a = node_voltages[resistor.node_a]
        voltage_b = node_voltages[resistor.node_b]

        current = (voltage_a - voltage_b) / resistor.resistance

        if not np.isfinite(current):
            raise ValueError("The solver produced non-finite results.")

        resistor_currents[resistor.name] = current

    # Extract voltage source currents from the solution.
    voltage_source_currents = {
        source.name: float(solution[node_count + index])
        for index, source in enumerate(circuit.voltage_sources)
    }

    return SimulationResult(
        node_voltages=node_voltages,
        resistor_currents=resistor_currents,
        voltage_source_currents=voltage_source_currents,
    )

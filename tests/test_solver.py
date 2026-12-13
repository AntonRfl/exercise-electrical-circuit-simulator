import pytest

from circuit_simulator.model import Circuit, Resistor, VoltageSource
from circuit_simulator.solver import solve_circuit


def create_voltage_divider():
    return Circuit(
        resistors=(
            Resistor("R1", "vin", "vout", 1000),
            Resistor("R2", "vout", "GND", 2000),
        ),
        voltage_sources=(
            VoltageSource("V1", "vin", "GND", 9),
        ),
    )


def test_voltage_divider_node_voltages():
    result = solve_circuit(create_voltage_divider())

    assert result.node_voltages["vin"] == pytest.approx(9.0)
    assert result.node_voltages["vout"] == pytest.approx(6.0)
    assert result.node_voltages["GND"] == pytest.approx(0.0)


def test_voltage_divider_resistor_currents():
    result = solve_circuit(create_voltage_divider())

    assert result.resistor_currents["R1"] == pytest.approx(0.003)
    assert result.resistor_currents["R2"] == pytest.approx(0.003)


def test_voltage_source_current():
    result = solve_circuit(create_voltage_divider())

    assert result.voltage_source_currents["V1"] == pytest.approx(-0.003)


def test_invalid_resistance():
    with pytest.raises(ValueError):
        Resistor("R1", "vin", "GND", -1000)

def test_resistor_rejects_non_string_name():
    with pytest.raises(ValueError, match="name must be a string"):
        Resistor(123, "A", "GND", 1000)


def test_resistor_rejects_non_string_node():
    with pytest.raises(ValueError, match="nodes must be strings"):
        Resistor("R1", 123, "GND", 1000)


def test_voltage_source_rejects_non_string_name():
    with pytest.raises(ValueError, match="name must be a string"):
        VoltageSource(123, "A", "GND", 9)

def test_solver_rejects_disconnected_nodes():
    circuit = Circuit(
        resistors=(
            Resistor("R1", "A", "B", 1000),
            Resistor("R2", "B", "C", 1000),
            Resistor("R3", "C", "A", 1000),
        ),
        voltage_sources=(),
    )

    with pytest.raises(ValueError, match="not connected to ground"):
        solve_circuit(circuit)

def test_solver_rejects_non_finite_resistor_current():
    circuit = Circuit(
        resistors=(
            Resistor("R1", "A", "B", 1e308),
        ),
        voltage_sources=(
            VoltageSource("V1", "A", "GND", 1e308),
            VoltageSource("V2", "B", "GND", -1e308),
        ),
    )

    with pytest.raises(ValueError, match="non-finite results"):
        solve_circuit(circuit)
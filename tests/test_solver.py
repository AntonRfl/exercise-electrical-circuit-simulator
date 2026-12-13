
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

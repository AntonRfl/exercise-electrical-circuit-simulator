
"""Data models and validation for simple DC electrical circuits."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Resistor:
    """An ideal resistor connected between two circuit nodes."""

    name: str
    node_a: str
    node_b: str
    resistance: float

    def __post_init__(self):
        if not isinstance(self.name, str):
            raise ValueError("Resistor name must be a string.")

        if not isinstance(self.node_a, str) or not isinstance(self.node_b, str):
            raise ValueError("Resistor nodes must be strings.")

        if not self.name.strip():
            raise ValueError("Resistor name must not be empty.")

        if not self.node_a.strip() or not self.node_b.strip():
            raise ValueError("Resistor nodes must not be empty.")

        if self.node_a == self.node_b:
            raise ValueError("A resistor must connect two different nodes.")

        if not isfinite(self.resistance) or self.resistance <= 0:
            raise ValueError("Resistance must be a positive finite value.")


@dataclass(frozen=True)
class VoltageSource:
    """An ideal DC voltage source."""

    name: str
    positive_node: str
    negative_node: str
    voltage: float

    def __post_init__(self):
        if not isinstance(self.name, str):
            raise ValueError("Voltage source name must be a string.")

        if not isinstance(self.positive_node, str) or not isinstance(self.negative_node, str):
            raise ValueError("Voltage source nodes must be strings.")

        if not self.name.strip():
            raise ValueError("Voltage source name must not be empty.")

        if not self.positive_node.strip() or not self.negative_node.strip():
            raise ValueError("Voltage source nodes must not be empty.")

        if self.positive_node == self.negative_node:
            raise ValueError("A voltage source must connect two different nodes.")

        if not isfinite(self.voltage):
            raise ValueError("Voltage must be a finite value.")


@dataclass(frozen=True)
class Circuit:
    """A DC circuit consisting of resistors and voltage sources."""

    resistors: tuple[Resistor, ...]
    voltage_sources: tuple[VoltageSource, ...]

    def __post_init__(self):
        if not self.resistors and not self.voltage_sources:
            raise ValueError("Circuit must contain at least one component.")

        component_names = [
            component.name
            for component in (*self.resistors, *self.voltage_sources)
        ]

        if len(component_names) != len(set(component_names)):
            raise ValueError("Component names must be unique.")

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY circuit_simulator/ circuit_simulator/
COPY examples/ examples/

RUN mkdir -p output

ENTRYPOINT ["python", "-m", "circuit_simulator.cli"]
CMD ["examples/voltage_divider.json"]

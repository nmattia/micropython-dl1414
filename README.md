# MicroPython DL1414 library

Supports `dl1414`, `dl1414t`, and probably more.

## Usage

```python
from dl1414 import DL1414

# Initialize with pin numbers in LSB to MSB order:
# - data_pins: [D0, D1, D2, D3, D4, D5, D6] (7 pins, LSB to MSB)
# - addr_pins: [A0, A1] (2 pins, LSB to MSB)
# - wr_pin: write enable pin (active low)
display = DL1414(
    data_pins=[8, 9, 10, 20, 1, 0, 21],
    addr_pins=[4, 3],
    wr_pin=2
)

# Write text to the display (max 4 characters)
display.write("HELLO")
```

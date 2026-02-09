import time

from machine import Pin

# TODO: async interface?
# TODO: turn off data + addr pins after write?
# TODO: make sleep duration configurable?


class DL1414:
    """
    Pin 1 is marked on chip. Then:

         MSB             LSB

         D6  D3  D2  D1  D0  GND

      |  12  11  10  9   8   7   |
      |                          |
      |   [11]  [10]  [01]  [00] | in the form: [A1 A0]
      |                          |
      |  1   2   3   4   5   6   |
         ^
         D5  D4  WR  A1  A0  VCC


    NOTE: the schematic above is correct. The official datasheet mixes up pins 10 and 11.

    The values of D6 - D0 are from the binary ASCII representations. For instance:

        'A' is decimal ASCII value 65
            is binary ASCII value 0b1000001
            is D6=1, D5=0, D4=0, D3=0, D2=0, D1=0, D0=1

    """

    def __init__(self, data_pins: list, addr_pins: list, wr_pins: list):
        """
        Initialize the DL1414 display driver.

        Args:
            data_pins: List of 7 pins in order [D0, D1, D2, D3, D4, D5, D6] (LSB to MSB).
            addr_pins: List of 2 pins in order [A0, A1] (LSB to MSB).
            wr_pins: List of write enable pins (active low), one per display, ordered
                left-to-right.
        """
        # Convert pin numbers to Pin objects if needed.
        if isinstance(data_pins[0], int):
            self.data_pins = [Pin(p, Pin.OUT) for p in data_pins]
        else:
            self.data_pins = list(data_pins)

        if isinstance(addr_pins[0], int):
            self.addr_pins = [Pin(p, Pin.OUT) for p in addr_pins]
        else:
            self.addr_pins = list(addr_pins)

        if isinstance(wr_pins[0], int):
            self.wr_pins = [Pin(p, Pin.OUT) for p in wr_pins]
        else:
            self.wr_pins = list(wr_pins)

        for pin in self.wr_pins:
            pin.value(1)  # Disable write (active low).

        self.num_displays = len(self.wr_pins)
        self.num_chars = self.num_displays * 4
        self.current_display = " " * self.num_chars

    def write_char(self, position: int, char: str):
        """
        Write a single character to a global position across all displays.

        Args:
            position: Global character position (0 = leftmost character).
            char: The character to display.
        """
        display_index = position // 4
        # Each chip addresses positions right-to-left (3 is leftmost, 0 is rightmost),
        # so we invert the position within the display.
        position_within_display = 3 - (position % 4)

        wr_pin = self.wr_pins[display_index]
        char_dec = ord(char)

        # At this point we expect !WR to be off (so WR is high).
        assert wr_pin.value()

        # Set data pins.
        for ix in range(0, 7):
            self.data_pins[ix].value(char_dec & (1 << ix))

        # Set address pins.
        self.addr_pins[0].value(position_within_display & (1 << 0))  # LSB
        self.addr_pins[1].value(position_within_display & (1 << 1))  # MSB

        # Write!
        wr_pin.value(0)  # Enable write (active low).
        time.sleep_us(1)  # Pin needs to be held for a bit.
        wr_pin.value(1)  # Disable write (active low).

    def write(self, text: str):
        """
        Write a string to the display.

        If the text is shorter than the total display width, it will be left-padded with
        spaces. If the text is longer, it will be truncated.

        Only characters that have changed since the last write will be sent to the display.
        """
        text = text.ljust(self.num_chars)[:self.num_chars].upper()

        # Write only characters that have changed.
        for position, char in enumerate(text):
            if char != self.current_display[position]:
                self.write_char(position, char)

        self.current_display = text

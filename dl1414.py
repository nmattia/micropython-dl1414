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

    def __init__(self, data_pins, addr_pins, wr_pin):
        """
        Initialize the DL1414 display driver.

        Args:
            data_pins: List of 7 pins in order [D0, D1, D2, D3, D4, D5, D6] (LSB to MSB).
            addr_pins: List of 2 pins in order [A0, A1] (LSB to MSB).
            wr_pin: The write enable pin (active low).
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

        if isinstance(wr_pin, int):
            self.wr_pin = Pin(wr_pin, Pin.OUT)
        else:
            self.wr_pin = wr_pin

        self.wr_pin.value(1)  # Disable write (active low).
        self.current_display = (
            "    "  # Track current display state (4 spaces initially).
        )

    def write_char(self, display_ix, char):
        """
        display_ix: from left to right, 3 2 1 0
        char: the char to display
        """
        char_dec = ord(char)

        # at this point we expect !WR to be off (so WR is high)
        assert self.wr_pin.value()

        # set data pins
        for ix in range(0, 7):
            self.data_pins[ix].value(
                char_dec & (1 << ix)
            )  # active takes 'truthy/falsy'

        # set address pins
        self.addr_pins[0].value(display_ix & (1 << 0))  # LSB
        self.addr_pins[1].value(display_ix & (1 << 1))  # MSB

        # write!
        self.wr_pin.value(0)  # enable write (active low)
        time.sleep_us(1)  # pin needs to be held for a bit
        self.wr_pin.value(1)  # disable write (active low)

    def write(self, text):
        """
        Write a string to the display.

        The DL1414 has 4 character positions, numbered from left to right as 3, 2, 1, 0.
        If the text is shorter than 4 characters, it will be left-padded with spaces.
        If the text is longer than 4 characters, only the first 4 characters will be written.

        Only characters that have changed since the last write will be sent to the display.
        """
        # Pad or truncate to 4 characters.
        text = ("%-4s" % text)[:4].upper()

        # Write only characters that have changed.
        for position, char in enumerate(text):
            if char != self.current_display[position]:
                self.write_char(3 - position, char)

        # Update the current display state.
        self.current_display = text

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

        self.data_pins = list(data_pins)
        self.addr_pins = list(addr_pins)
        self.wr_pin = wr_pin
        wr_pin.value(1) # disable write (active low)


    def write_char(self, display_ix, char):
        """
            display_ix: from left to right, 3 2 1 0
            char: the char to display
        """
        char_dec = ord(char)

        # at this point we expect !WR to be off (so WR is high)
        assert(self.wr_pin.value())

        # set data pins
        for ix in range(0, 7):
            self.data_pins[ix].value(char_dec & (1 << ix)) # active takes 'truthy/falsy'

        # set address pins
        self.addr_pins[0].value(display_ix & (1 << 0)) # LSB
        self.addr_pins[1].value(display_ix & (1 << 1)) # MSB

        # write!
        self.wr_pin.value(0) # enable write (active low)
        time.sleep_us(1) # pin needs to be held for a bit
        self.wr_pin.value(1) # disable write (active low)

tp = [ 21, 20, 10, 9, 8 ]


bt = [ 0, 1, 2, 3, 4 ]

data_pins = [Pin(p, Pin.OUT) for p in [tp[4], tp[3], tp[2], tp[1], bt[1], bt[0], tp[0]] ]
addr_pins = [Pin(p, Pin.OUT) for p in [bt[4], bt[3]]]

wr_r = Pin(bt[2], Pin.OUT)
wr_l = Pin(7, Pin.OUT)

alnum_r = DL1414(data_pins = data_pins, addr_pins = addr_pins, wr_pin = wr_r)
alnum_l = DL1414(data_pins = data_pins, addr_pins = addr_pins, wr_pin = wr_l)

alnum_l.write_char(3, 'D')
alnum_l.write_char(2, 'I')
alnum_l.write_char(1, 'S')
alnum_l.write_char(0, 'P')
alnum_r.write_char(3, 'L')
alnum_r.write_char(2, 'A')
alnum_r.write_char(1, 'Y')
alnum_r.write_char(0, 'S')

# ISO 8583 Parser

A small Python parser for ISO 8583 financial messages, the format card
networks and banks use for authorizations, purchases and reversals.

It reads ASCII messages with a hex bitmap, supports the secondary bitmap
(fields 65-128) and fixed, LL and LLL fields, and checks lengths and
characters against the 1987 field definitions. Card numbers and track
data are masked in the output.

## Files

- `fields.py` - field definitions
- `parser.py` - parsing logic
- `main.py` - prints parsed messages

## Usage

Requires Python 3.8+, no dependencies.

    python3 main.py
    python3 main.py 0800822000000000000004000000000000001219024600000001301

## Limitations

Real networks customise field formats and often use BCD or EBCDIC
encoding and their own headers. This parser follows the base 1987 spec.

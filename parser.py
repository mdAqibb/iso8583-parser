"""Parses ASCII ISO 8583 messages with a hex encoded bitmap."""
import re

from fields import FIELDS, FIXED, LL

CHARSETS = {
    "n": r"[0-9]*",
    "an": r"[A-Za-z0-9 ]*",
    "ans": r"[ -~]*",
    "z": r"[0-9=D]*",
    "xn": r"[CD][0-9]+",
    "b": r"[0-9A-Fa-f]*",
}


class ParseError(ValueError):
    pass


def parse(message):
    """Returns (mti, {field number: value})."""
    pos = 0

    def take(count, label):
        nonlocal pos
        chunk = message[pos:pos + count]
        if len(chunk) < count:
            raise ParseError(f"{label}: expected {count} chars at offset {pos}, got {len(chunk)}")
        pos += count
        return chunk

    mti = take(4, "MTI")
    if not mti.isdigit():
        raise ParseError(f"MTI is not numeric: {mti!r}")

    bitmap = take(16, "Primary bitmap")
    if bitmap[0] in "89ABCDEFabcdef":  # bit 1 set
        bitmap += take(16, "Secondary bitmap")
    if not re.fullmatch(r"[0-9A-Fa-f]+", bitmap):
        raise ParseError("Bitmap is not valid hex")

    fields = {}
    for number in present_fields(bitmap):
        if number not in FIELDS:
            raise ParseError(f"Field {number} is set in the bitmap but not defined")
        name, kind, length_type, max_len = FIELDS[number]
        label = f"Field {number} ({name})"

        if length_type == FIXED:
            length = max_len
        else:
            prefix = take(2 if length_type == LL else 3, label + " length")
            if not prefix.isdigit():
                raise ParseError(f"{label}: bad length prefix {prefix!r}")
            length = int(prefix)
            if length > max_len:
                raise ParseError(f"{label}: length {length} exceeds max {max_len}")

        # binary fields arrive as hex, two chars per byte
        value = take(length * 2 if kind == "b" else length, label)
        if not re.fullmatch(CHARSETS[kind], value):
            raise ParseError(f"{label}: invalid characters for type {kind}")
        fields[number] = value

    if pos != len(message):
        raise ParseError(f"{len(message) - pos} trailing chars after last field")
    return mti, fields


def present_fields(bitmap):
    bits = bin(int(bitmap, 16))[2:].zfill(len(bitmap) * 4)
    # bit 1 only flags the secondary bitmap
    return [i + 1 for i, bit in enumerate(bits) if bit == "1" and i > 0]

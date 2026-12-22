"""Usage:
    python3 main.py              parse the sample messages
    python3 main.py <message>    parse your own
"""
import sys

from fields import FIELDS
from parser import ParseError, parse

SAMPLES = {
    "Purchase request": "0200723C448008C08000164111111111111111000000000000010000"
                        "121902460012345602460012192912541105100635302123456"
                        "TERM0001MERCHANT0000001356",
    "Purchase response": "02107020000002808000164111111111111111000000000000010000"
                         "12345600TERM0001356",
    "Echo test": "0800822000000000000004000000000000001219024600000001301",
}

MTI_CLASS = {"1": "Authorization", "2": "Financial", "3": "File action",
             "4": "Reversal", "5": "Reconciliation", "6": "Administrative",
             "8": "Network management"}
MTI_FUNCTION = {"0": "request", "1": "response", "2": "advice", "3": "advice response"}


def mask(number, value):
    if number == 2 and len(value) > 10:
        return value[:6] + "*" * (len(value) - 10) + value[-4:]
    if number in (35, 36, 45, 52, 55):
        return f"<{len(value)} chars hidden>"
    return value


def show(title, message):
    print(f"\n{title}\n{'-' * len(title)}")
    try:
        mti, fields = parse(message)
    except ParseError as e:
        print(f"Error: {e}")
        return False

    kind = f"{MTI_CLASS.get(mti[1], 'Unknown')} {MTI_FUNCTION.get(mti[2], '')}".strip()
    print(f"MTI  {mti}  {kind}")
    for number, value in fields.items():
        print(f"{number:>3}  {FIELDS[number][0]:<42} {mask(number, value)}")
    return True


def main(args):
    if args and args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    if args:
        return 0 if show("Message", args[0].strip()) else 1
    for title, message in SAMPLES.items():
        show(title, message)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

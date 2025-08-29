import sys
from chatui import print_message


def usage(msg: str):
    print("usage: {msg}", file=sys.stderr)


def log(status: str, msg: str):
    print(f'status={status}, msg="{msg}"')

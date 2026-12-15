"""Interactive proof of access to the owner's macOS account."""
import sys

from .local import issue

if __name__ == "__main__":
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        sys.exit("Odemčení vyžaduje místní interaktivní terminál.")
    print("Cockpit → Pošta Samanthy · jednorázový kód na dvě minuty")
    print(issue())

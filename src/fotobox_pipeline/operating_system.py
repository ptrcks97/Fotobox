from enum import Enum


class OperatingSystem(str, Enum):
    APPLE = "apple"
    WINDOWS = "windows"


def ask_for_operating_system() -> OperatingSystem:
    choices = {
        "1": OperatingSystem.APPLE,
        "apple": OperatingSystem.APPLE,
        "mac": OperatingSystem.APPLE,
        "macos": OperatingSystem.APPLE,
        "2": OperatingSystem.WINDOWS,
        "windows": OperatingSystem.WINDOWS,
        "win": OperatingSystem.WINDOWS,
    }

    while True:
        print("Welches Betriebssystem verwendest du?")
        print("  1) Apple")
        print("  2) Windows")

        answer = input("Auswahl: ").strip().casefold()
        operating_system = choices.get(answer)

        if operating_system is not None:
            return operating_system

        print("Ungültige Auswahl. Bitte Apple oder Windows wählen.\n")

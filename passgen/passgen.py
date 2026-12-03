#!/usr/bin/env python3
"""
passgen — make passwords, passphrases, and PINs. Offline, no fuss.

    passgen             a 16-character password
    passgen 24          a 24-character password
    passgen words       a 4-word passphrase
    passgen words 5     a 5-word passphrase
    passgen pin         a 6-digit PIN

Uses Python's `secrets` module (real randomness, not the toy kind).
One file, standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import secrets
import string
import sys

VERSION = "1.0.0"

WORDS = (
    "apple river stone cloud tiger piano garden rocket silver meadow "
    "harbor lantern copper willow falcon marble velvet cinder breeze "
    "saddle pepper rocket wizard blanket cactus dagger ember fjord "
    "garnet hammer island jungle kettle lemon magnet nectar onyx "
    "puzzle quartz raven saffron timber umbrella violet walnut xenon "
    "yonder zephyr anchor beacon cinder delta echo foxtrot glacier "
    "harvest ink jet keeper lagoon mosaic nomad orchid pioneer quest "
    "ridge summit tundra umbra vortex whisper yellow zenith compass "
    "drifter emberly falconer granite hollow ivory jasper kindle "
    "luminous mercury nutmeg obsidian prairie quiver rowan sorrel "
    "tempest ursa vesper wanderer yarrow zinnia"
).split()


def password(length):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def passphrase(count):
    return "-".join(secrets.choice(WORDS) for _ in range(count))


def pin(digits):
    return "".join(secrets.choice(string.digits) for _ in range(digits))


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("passgen " + VERSION)
        return 0
    try:
        if not args:
            print(password(16))
        elif args[0] == "words":
            count = int(args[1]) if len(args) > 1 else 4
            if not 1 <= count <= 20:
                raise ValueError
            print(passphrase(count))
        elif args[0] == "pin":
            digits = int(args[1]) if len(args) > 1 else 6
            if not 1 <= digits <= 32:
                raise ValueError
            print(pin(digits))
        else:
            length = int(args[0])
            if not 4 <= length <= 256:
                raise ValueError
            print(password(length))
    except ValueError:
        print("passgen: usage: passgen [length] | passgen words [count] "
              "| passgen pin [digits]")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
passgen — make passwords, passphrases, and PINs. Offline, no fuss.

    passgen             a 16-character password
    passgen 24          a 24-character password
    passgen words       a 4-word passphrase
    passgen words 5     a 5-word passphrase
    passgen pin         a 6-digit PIN
    passgen --passphrase            a 4-word passphrase with a trailing
                                    number and an entropy estimate, like
                                    lantern-river-tiger-7
    passgen --passphrase --words 6  a 6-word passphrase
    passgen --passphrase --sep _    use a different separator
    passgen --passphrase --no-number  no trailing number

Uses Python's `secrets` module (real randomness, not the toy kind).
One file, standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import math
import secrets
import string
import sys

VERSION = "1.1.0"

WORDS = (
    "apple river stone cloud tiger piano garden rocket "
    "silver meadow harbor lantern copper willow falcon marble "
    "velvet breeze saddle pepper wizard blanket cactus dagger "
    "ember garnet hammer island jungle kettle lemon magnet "
    "nectar onyx puzzle quartz raven timber umbrella violet "
    "walnut yonder zephyr anchor beacon delta echo glacier "
    "harvest keeper lagoon mosaic nomad orchid pioneer quest "
    "ridge summit tundra whisper yellow compass granite hollow "
    "ivory jasper kindle mercury nutmeg obsidian prairie quiver "
    "rowan sorrel tempest wanderer yarrow banana orange purple "
    "monkey donkey turtle rabbit mouse horse sheep goat "
    "pig cow duck goose frog snake bear wolf "
    "deer fox cat dog bird fish lion zebra "
    "panda koala camel eagle owl bat bee ant "
    "spider crab shrimp snail sun moon star sky "
    "rain snow wind fire water earth sand rock "
    "hill valley lake ocean sea beach forest tree "
    "leaf flower grass plant root branch vine rose "
    "tulip daisy lily iris fern moss pine oak "
    "maple cedar birch elm ash berry melon grape "
    "peach pear plum kiwi mango lime cherry red "
    "blue green pink black white brown gray gold "
    "bronze coral amber ruby pearl opal jade topaz "
    "crystal diamond silk cotton linen wool leather wooden "
    "metal plastic glass paper clay table chair desk "
    "lamp clock watch phone book pen pencil key "
    "door window wall floor roof stair bridge road "
    "street city town village farm barn house home "
    "kitchen bedroom bath park school office store market "
    "hotel bread milk cheese egg butter honey sugar "
    "salt rice pasta pizza cake cookie candy coffee "
    "tea juice soup salad fruit happy sunny funny "
    "brave kind gentle quiet calm clever proud merry "
    "jolly lucky rapid swift steady strong sweet fresh "
    "clean bright dark light soft hard warm cold "
    "cool dry wet new old young big small "
    "tall short long wide run jump walk dance "
    "sing play read write cook bake swim climb "
    "ride drive fly sail row dig build make "
    "take give find keep help love live learn "
    "teach speak listen look see hear feel think "
    "dream wish hope smile laugh morning evening night "
    "day week month year spring summer autumn winter "
    "monday friday sunday today tomorrow dawn dusk noon "
    "midnight hour minute second time king queen prince "
    "princess knight witch dragon unicorn fairy giant elf "
    "dwarf goblin troll phoenix mermaid pirate sailor captain "
    "soldier guard hunter farmer baker chef artist singer "
    "dancer writer poet teacher doctor nurse driver pilot "
    "guitar violin trumpet drum flute harp banjo cello"
).split()


def password(length):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def passphrase(count):
    return "-".join(secrets.choice(WORDS) for _ in range(count))


def passphrase_with_number(count, sep, number):
    text = sep.join(secrets.choice(WORDS) for _ in range(count))
    if number:
        text += sep + str(secrets.randbelow(10))
    return text


def entropy_bits(count, number):
    bits = count * math.log2(len(WORDS))
    if number:
        bits += math.log2(10)
    return bits


def pin(digits):
    return "".join(secrets.choice(string.digits) for _ in range(digits))


USAGE = ("passgen: usage: passgen [length] | passgen words [count] "
         "| passgen pin [digits] | passgen --passphrase [--words N] "
         "[--sep SEP] [--no-number]")


def run_passphrase(args):
    count = 4
    sep = "-"
    number = True
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--words" or arg.startswith("--words="):
            if arg == "--words":
                i += 1
                if i >= len(args):
                    raise ValueError
                value = args[i]
            else:
                value = arg.split("=", 1)[1]
            count = int(value)
            if not 1 <= count <= 20:
                raise ValueError
        elif arg == "--sep" or arg.startswith("--sep="):
            if arg == "--sep":
                i += 1
                if i >= len(args):
                    raise ValueError
                sep = args[i]
            else:
                sep = arg.split("=", 1)[1]
            if not sep:
                raise ValueError
        elif arg == "--no-number":
            number = False
        elif arg == "--number":
            number = True
        else:
            raise ValueError
        i += 1
    text = passphrase_with_number(count, sep, number)
    print(text + "  (~" + format(entropy_bits(count, number), ".1f") +
          " bits of entropy)")
    return 0


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("passgen " + VERSION)
        return 0
    try:
        if not args:
            print(password(16))
        elif args[0] == "--passphrase":
            return run_passphrase(args[1:])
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
        print(USAGE)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

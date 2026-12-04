#!/usr/bin/env python3
"""
morse — talk in dots and dashes.

    morse hello world       text to morse
    morse -d .... . .-..    morse back to text
    morse --quiz            practice quiz: read the dots, type the letter

One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import random
import sys

VERSION = "1.1.0"

CODE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "!": "-.-.--",
    "'": ".----", "-": "-....-", "/": "-..-.", "(": "-.--.", ")": "-.--.-",
    ":": "---...", "=": "-...-", "+": ".-.-.", "@": ".--.-.",
}
BACK = {v: k for k, v in CODE.items()}
WORDS = ["SOS", "HELLO", "CAT", "DOG", "SUN", "MOON", "CODE", "TREE",
         "FISH", "BIRD"]


def encode(text):
    words = []
    for word in text.upper().split():
        letters = [CODE[ch] for ch in word if ch in CODE]
        if letters:
            words.append(" ".join(letters))
    return "  /  ".join(words)


def decode(text):
    out = []
    for token in text.replace("/", " / ").split():
        if token == "/":
            out.append(" ")
        else:
            out.append(BACK.get(token, "?"))
    return "".join(out).strip()


def quiz():
    letters = [ch for ch in CODE if ch.isalpha()]
    score = streak = answered = 0
    print("morse quiz — type what each pattern says. Ctrl+C to stop.")
    try:
        while True:
            if answered == 10:
                print("words round — now whole words!")
            if answered < 10:
                answer = random.choice(letters)
                pattern = CODE[answer]
            else:
                answer = random.choice(WORDS)
                pattern = encode(answer)
            guess = input(pattern + "  > ").strip().upper()
            answered += 1
            if guess == answer:
                score += 1
                streak += 1
                print(f"right! score {score}  streak {streak}")
            else:
                streak = 0
                print(f"nope — that was {answer}. score {score}  streak {streak}")
    except (EOFError, KeyboardInterrupt):
        print()
    print(f"quiz over — score {score} right out of {answered}")
    return 0


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("morse " + VERSION)
        return 0
    if not args:
        print("morse: usage: morse your words | morse -d .... . .-..")
        return 1
    if args[0] in ("-q", "--quiz"):
        return quiz()
    if args[0] in ("-d", "--decode"):
        if len(args) < 2:
            print("morse: -d needs some dots and dashes")
            return 1
        print(decode(" ".join(args[1:])))
    else:
        print(encode(" ".join(args)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

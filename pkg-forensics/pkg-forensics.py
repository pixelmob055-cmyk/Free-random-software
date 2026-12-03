#!/usr/bin/env python3
"""
pkg-forensics — a small detective for Arch package build files.

Give it a PKGBUILD (or the folder holding one) BEFORE you build, and
it examines the evidence: where the downloads really come from,
whether the files are sealed with checksums, and whether anything in
the build or install scripts does something sneaky.

    pkg-forensics <folder>        examine the PKGBUILD in a folder
    pkg-forensics <PKGBUILD>      or point straight at the file

It asks three questions:

    Question 1: Where does it come from?
    Question 2: Is it sealed?
    Question 3: Does it do anything sneaky?

Exit code: 0 = no danger signs found, 1 = danger signs (or a mistake
in how the tool was called). That makes it usable in scripts too.

HONEST NOTE
    This tool only finds the bad patterns it knows about.
    "No danger signs" does NOT prove a package is safe.
    Reading the package yourself is still the real audit.
    This tool is a flashlight, not a guard dog.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea & logo by pixel mob. Code by Wren. MIT license.
"""

import argparse
import os
import sys

VERSION = "1.0.0"


# ----------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------

def read_lines(path):
    """Read a file and give back its lines, as a list of strings."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def domain_of(url):
    """Pull the website name out of a web address.
    Example: 'https://github.com/mayadev/pixelpad' -> 'github.com'
    Returns '' if there is no website in the text."""
    if "://" not in url:
        return ""
    rest = url.split("://", 1)[1]        # drop the 'https://' part
    domain = rest.split("/", 1)[0]       # keep only up to the first '/'
    return domain.strip().strip('"').strip("'")


def get_block(lines, start_word):
    """Get the text inside a block that looks like:
        start_word=('first thing'
                    'second thing')
    Blocks like source=(...) can stretch over many lines.
    This collects lines from the one containing 'start_word=('
    until the line that closes the bracket."""
    collected = []
    inside = False
    for line in lines:
        if not inside and (start_word + "=(") in line:
            inside = True
            collected.append(line)
            if line.count(")") >= 1 and line.index(")") > line.index("("):
                break                    # block opened and closed on one line
            continue
        if inside:
            collected.append(line)
            if ")" in line:
                break
    return "\n".join(collected)


def get_value(lines, name):
    """Get the value of a simple line like:  url="https://..."
    Returns the text inside the quotes, or '' if not found."""
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(name + "="):
            value = stripped.split("=", 1)[1]
            return value.strip().strip('"').strip("'")
    return ""


def function_bodies(lines):
    """Split the file into its functions.
    A function looks like:
        build() {
          ...lines...
        }
    Returns a dictionary: { 'build': [lines...], 'package': [lines...] }
    Lines that are not inside any function come back under the key ''."""
    bodies = {"": []}
    current = ""
    for line in lines:
        stripped = line.strip()
        if stripped.endswith("() {"):
            current = stripped.split("(", 1)[0]   # the function's name
            bodies[current] = []
        elif stripped == "}" and current != "":
            current = ""                            # function ended
        else:
            bodies[current].append(line)
    return bodies


# ----------------------------------------------------------------------
# Question 1: Where does it come from?
# The download must come from the program's real home (the url line).
# ----------------------------------------------------------------------

def check_where_from(lines, report):
    url = get_value(lines, "url")
    home = domain_of(url)
    if not home:
        report.warn("No url found — cannot tell what the program's real home is.")
        return
    report.ok("The program's real home is: " + home)

    source_block = get_block(lines, "source")
    for word in source_block.replace("(", " ").replace(")", " ").split():
        word = word.strip().strip('"').strip("'")
        if "::" in word:                 # 'name::address' — keep the address part
            word = word.split("::", 1)[1]
        found = domain_of(word)
        if found and found != home:
            report.danger("A download comes from '" + found +
                          "' but the real home is '" + home + "'. Mismatch!")
        elif found:
            report.ok("A download comes from " + found + " — matches the home.")


# ----------------------------------------------------------------------
# Question 2: Is it sealed?
# sha256sums is the seal. 'SKIP' means no seal.
# SKIP is allowed ONLY for git downloads (git checks itself).
# ----------------------------------------------------------------------

def check_sealed(lines, report):
    sums = get_block(lines, "sha256sums")
    if not sums:
        report.warn("No sha256sums found — there is no seal to check.")
        return
    if "'SKIP'" not in sums and '"SKIP"' not in sums:
        report.ok("sha256sums has a real seal (not SKIP).")
        return
    # There IS a SKIP. Fine for git, bad for plain files.
    source_block = get_block(lines, "source")
    if "git+" in source_block or "svn+" in source_block or "hg+" in source_block:
        report.ok("SKIP is used, but the source is a git download. "
                  "Git checks itself, so SKIP is allowed here.")
    else:
        report.danger("sha256sums says SKIP on a plain file download. "
                      "No seal — the file could be swapped and nobody would know.")


# ----------------------------------------------------------------------
# Question 3: Does it do anything sneaky?
# We look for the known bad shapes, one pattern at a time.
# ----------------------------------------------------------------------

BAD_PATTERNS = [
    # (words that must ALL be in the line, what it means)
    (("curl", "|"),  "Downloads code and runs it unseen (curl piped into a shell)."),
    (("wget", "|"),  "Downloads code and runs it unseen (wget piped into a shell)."),
    (("base64",),    "Scrambled (base64) text. If you cannot read it, you cannot trust it."),
    (("eval",),      "eval runs text as code. Often used to hide what really runs."),
    (("sudo",),      "sudo inside a build script. Build scripts never need it."),
]


def check_sneaky(lines, report, filename):
    bodies = function_bodies(lines)

    # 3a. Bad patterns, anywhere in the file.
    for number, line in enumerate(lines, start=1):
        low = line.lower()
        for words, meaning in BAD_PATTERNS:
            if all(w in low for w in words) and ("bash" in low or "sh" in low or "base64" in low or "eval" in low or "sudo" in low):
                report.danger(filename + " line " + str(number) + ": " + meaning)
                break

    # 3b. Downloads hiding inside build() or package().
    #     Everything a package needs should already be in source=(...).
    for func in ("build", "package", "prepare"):
        for line in bodies.get(func, []):
            low = line.lower()
            if ("curl" in low or "wget" in low) and "|" not in low:
                report.danger("A download happens inside " + func + "(). "
                              "Downloads belong in source=(...), where you can see them.")

    # 3c. In package(), every write must land inside "$pkgdir" (the box).
    for line in bodies.get("package", []):
        if ("install" in line or " cp " in line or " mv " in line):
            if (" /usr/" in line or " /etc/" in line) and "$pkgdir" not in line:
                report.danger("package() writes straight onto the real computer, "
                              "not inside \"$pkgdir\": " + line.strip())


def check_install_file(path, report):
    """The .install file runs as ROOT on the user's machine.
    Its code must live INSIDE its functions. Code outside is a known
    hiding place for malware (a real case hid there in 2018, and
    another in 2026)."""
    lines = read_lines(path)
    name = os.path.basename(path)

    bodies = function_bodies(lines)
    for line in bodies.get("", []):
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            report.danger(name + ": code sits OUTSIDE the functions: " + stripped)

    for number, line in enumerate(lines, start=1):
        low = line.lower()
        if "systemctl enable" in low or "systemctl start" in low:
            report.danger(name + " line " + str(number) +
                          ": turns a service on by itself. That is the user's choice, not the package's.")
        if "curl" in low or "wget" in low:
            report.danger(name + " line " + str(number) +
                          ": downloads something at install time. Installs must work offline.")

    # Also run the general sneaky-pattern scan on this file.
    check_sneaky(lines, report, name)


# ----------------------------------------------------------------------
# The report: a notebook the checks write their findings into.
# ----------------------------------------------------------------------

class Report:
    def __init__(self):
        self.dangers = 0
        self.checks = 0

    def ok(self, text):
        print("  [ok]     " + text)

    def warn(self, text):
        self.checks += 1
        print("  [check]  " + text)

    def danger(self, text):
        self.dangers += 1
        print("  [DANGER] " + text)


def examine(pkgbuild):
    """Run the three questions over one PKGBUILD and its folder.
    Returns the Report with the counts."""
    folder = os.path.dirname(os.path.abspath(pkgbuild))
    lines = read_lines(pkgbuild)
    report = Report()

    print("Examining: " + pkgbuild)
    print()
    print("Question 1: Where does it come from?")
    check_where_from(lines, report)
    print()
    print("Question 2: Is it sealed?")
    check_sealed(lines, report)
    print()
    print("Question 3: Does it do anything sneaky?")
    check_sneaky(lines, report, "PKGBUILD")

    # Any .install files in the same folder get examined too.
    for name in sorted(os.listdir(folder)):
        if name.endswith(".install"):
            check_install_file(os.path.join(folder, name), report)
    return report


def main():
    parser = argparse.ArgumentParser(
        prog="pkg-forensics",
        description="Examine an Arch PKGBUILD for danger signs before you build it.",
    )
    parser.add_argument("path", help="a folder holding a PKGBUILD, or a PKGBUILD file itself")
    parser.add_argument("-version", action="version", version=f"pkg-forensics {VERSION}")
    args = parser.parse_args()

    if os.path.isdir(args.path):
        pkgbuild = os.path.join(args.path, "PKGBUILD")
    else:
        pkgbuild = args.path
    if not os.path.isfile(pkgbuild):
        print("pkg-forensics: I cannot find a PKGBUILD at: " + args.path)
        return 1

    print("pkg-forensics " + VERSION + " — examining the evidence.")
    print()
    report = examine(pkgbuild)

    print()
    if report.dangers > 0:
        print("VERDICT: " + str(report.dangers) + " danger sign(s) found.")
        print("Do not build this package until a person has read it")
        print("and explained every danger sign.")
        return 1
    if report.checks > 0:
        print("VERDICT: no danger signs, but " + str(report.checks) +
              " thing(s) are worth a closer look.")
    else:
        print("VERDICT: no danger signs found by these checks.")
    print("That does NOT prove the package is safe — it only means")
    print("none of the known bad patterns are in it.")
    print("Reading it yourself is still the real audit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

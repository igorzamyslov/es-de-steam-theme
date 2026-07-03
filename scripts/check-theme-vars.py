#!/usr/bin/env python3
"""Verify every ${variable} used in the theme XML has a <variables> definition somewhere.

ES-DE resolves theme variables globally, in declaration order, by plain text substitution;
an undefined variable renders literally (or blanks the property) with no warning, so a
typo'd or renamed variable is easy to ship. This walks every XML file under the theme
(INCLUDING the vendored system-metadata, which legitimately defines variables the theme
consumes, e.g. ${systemName}/${systemColor}), collects all defined variable names, and
checks every ${...} use against the set.

Limitations (deliberate): declaration ORDER is not checked (it depends on the per-system
include chain), only existence. Runtime-provided properties (${system.*}) are allowlisted.
"""
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME = os.path.join(REPO, "steam-ui")
RUNTIME = {"system.theme", "system.fullName", "system.name"}


def main():
    defined, used = set(), {}
    for fp in glob.glob(os.path.join(THEME, "**", "*.xml"), recursive=True):
        with open(fp, encoding="utf-8", errors="replace") as fh:
            body = re.sub(r"<!--.*?-->", "", fh.read(), flags=re.S)
        for blk in re.findall(r"<variables>(.*?)</variables>", body, flags=re.S):
            defined.update(re.findall(r"<([A-Za-z][A-Za-z0-9]*)>", blk))
        for var in re.findall(r"\$\{([A-Za-z][A-Za-z0-9.]*)\}", body):
            used.setdefault(var, set()).add(os.path.relpath(fp, REPO))

    undefined = {v: fps for v, fps in used.items() if v not in defined and v not in RUNTIME}
    if undefined:
        print("FAIL: variables used but never defined in any <variables> block:")
        for var, fps in sorted(undefined.items()):
            print(f"  ${{{var}}}  used in: " + ", ".join(sorted(fps)[:4]))
        return 1
    print(f"OK: {len(used)} distinct variables all resolve "
          f"({len(defined)} defined, {len(RUNTIME)} runtime).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

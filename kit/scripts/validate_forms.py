#!/usr/bin/env python3
"""Validates every XLSForm of a folder. Exit code 1 if one is invalid.

Usage: kit/.venv/bin/python kit/scripts/validate_forms.py [folder]      (default: forms)
Needs pyxform:  python3 -m venv kit/.venv && kit/.venv/bin/python -m pip install pyxform

Three checks per form:
1. pyxform converts it (structure, references between questions, choice lists);
2. its formulas only call functions that the form engine of the mobile app knows: pyxform accepts any name,
   and the form then fails on the phone;
3. no cell still shows "ADAPT:" to the agents.
With a Java runtime, ODK Validate also runs. Without it, the summary says so.
"""
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

try:
    from pyxform.xls2xform import convert
except ImportError:
    sys.exit(__doc__)

# Functions evaluated by JavaRosa (XPathFuncExpr.java, Dec. 2026), plus those that ODK Collect adds.
KNOWN = set("""abs acos area asin atan atan2 base64-decode boolean boolean-from-string checklist coalesce concat contains
cos count count-non-empty count-selected date date-time decimal-date-time decimal-time depend digest distance enclosed-area
ends-with exp exp10 extract-signed false format-date format-date-time geofence if indexed-repeat instance int is-selected
join log log10 max min normalize-space not now number once pi position pow property random randomize regex round selected
selected-at sin sqrt starts-with string string-length substr substring-after substring-before sum tan today translate true
uuid version weighted-checklist current pulldata jr:choice-name jr:itext""".split())
OPERATORS = {"and", "or", "div", "mod"}
FORMULAS = {"calculate", "constraint", "relevant", "required", "readonly", "value", "nodeset", "ref"}
ADVICE = {"ceiling": "to round up a division by 2, write int((x + 1) div 2)", "floor": "write int(x)"}


def java_works():
    try:
        return subprocess.run(["java", "-version"], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def problems(path, java):
    try:
        xform = convert(xlsform=str(path), validate=java).xform
    except Exception as e:  # noqa: BLE001  any failure means that the form is not valid
        return [f"{type(e).__name__}: {e}"]
    found = []
    for element in ET.fromstring(xform).iter():
        for attribute, formula in element.attrib.items():
            if attribute.split("}")[-1] not in FORMULAS:
                continue
            code = re.sub(r"'[^']*'|\"[^\"]*\"", "''", formula)
            for name in re.findall(r"([A-Za-z_][\w.:-]*)\s*\(", code):
                if name not in KNOWN and name not in OPERATORS:
                    where = element.get("nodeset") or element.get("ref") or element.tag.split("}")[-1]
                    advice = f" ({ADVICE[name]})" if name in ADVICE else ""
                    found.append(f"{where}: the mobile app does not know the function {name}(){advice}")
    if "ADAPT:" in xform:
        found.append(f"{xform.count('ADAPT:')} text(s) still start with ADAPT:")
    return list(dict.fromkeys(found))


def main():
    folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "forms")
    files = sorted(p for p in folder.glob("*.xlsx") if not p.name.startswith("~$"))
    if not files:
        sys.exit(f"No .xlsx file in {folder}")
    java, bad = java_works(), 0
    for path in files:
        found = problems(path, java)
        bad += bool(found)
        print(f"{'ERROR' if found else 'OK   '} {path}")
        for p in found:
            print(f"      {p}")
    print(f"{len(files) - bad} valid, {bad} invalid" + ("" if java else " (ODK Validate not run: no Java on this computer)"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

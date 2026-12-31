#!/usr/bin/env python3
"""Connects the campaign folder to IASO, without ever displaying the access key.

  python3 kit/scripts/connect.py login <address>   opens the page of the user's key, waits until they copy it, checks it, saves it
  python3 kit/scripts/connect.py save <address>    the same without opening the page nor waiting: the key is already copied
  python3 kit/scripts/connect.py file <address>    when the clipboard cannot be read: opens the file where they paste the key
  python3 kit/scripts/connect.py check             with the key already saved: who is connected, and which rights are missing
  python3 kit/scripts/connect.py forget            removes the key from the file

<address> is the address of their IASO, for example demo.openiaso.com. The key is saved in iaso_config.txt, in the
current folder. A key already saved is replaced only by a new one that IASO has accepted.
"""

import http.client
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from urllib.request import Request, urlopen


# --- connection (the same block is in connect.py, iaso.py and serve_page.py)
# Python asks the server to close the connection after each answer. The proxy of some agent sandboxes then loses the end of
# the large ones ("IncompleteRead"), so ask to keep it open.
class _KeepAlive(http.client.HTTPSConnection):
    def putheader(self, header, *values):
        super().putheader(header, *(("keep-alive",) if header.lower() == "connection" else values))


class _KeepAliveHandler(urllib.request.HTTPSHandler):
    def https_open(self, req):
        return self.do_open(_KeepAlive, req)


class _Redirect(urllib.request.HTTPRedirectHandler):
    """Python sends the access key again after a redirection, even to another server: leave it out in that case."""

    def redirect_request(self, req, *args):
        new = super().redirect_request(req, *args)
        if new is not None and (new.type, new.host) != (req.type, req.host):
            new.remove_header("Authorization")
        return new


urllib.request.install_opener(urllib.request.build_opener(_KeepAliveHandler, _Redirect))
# --- end of connection

FILE = pathlib.Path("iaso_config.txt")
WAIT = 100  # seconds: agents often stop a command after 2 minutes
KEY = re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+")
POWERSHELL = ["-NoProfile", "-Command"]
# What the setup needs in IASO. The parts that have a name can be left out of the campaign.
MODULES = {"DATA_COLLECTION_FORMS": None, "ENTITIES": None, "STOCK_MANAGEMENT": "the Stock app", "EMBEDDED_LINKS": "the web pages"}
PERMISSIONS = {
    **dict.fromkeys(("iaso_forms", "iaso_projects", "iaso_org_units", "iaso_org_unit_types", "iaso_entities", "iaso_entity_type_write",
                     "iaso_workflows", "iaso_users", "iaso_sources", "iaso_write_sources")),
    "iaso_stock_management": "the Stock app", "iaso_page_write": "the web pages", "iaso_reports": "the reports in the mobile apps",
}
# How to read the clipboard, and how to empty it (command, standard input).
CLIPBOARDS = [
    (["pbpaste"], ["pbcopy"]),
    (["wl-paste", "--no-newline"], ["wl-copy", "--clear"]),
    (["xclip", "-selection", "clipboard", "-o"], ["xclip", "-selection", "clipboard"]),
    (["xsel", "-b", "-o"], ["xsel", "-b", "-c"]),
    (["powershell", *POWERSHELL, "Get-Clipboard -Raw"], ["powershell", *POWERSHELL, "Set-Clipboard -Value $null"]),
    (["powershell.exe", *POWERSHELL, "Get-Clipboard -Raw"], ["powershell.exe", *POWERSHELL, "Set-Clipboard -Value $null"]),
]


def run(command):
    """The output of the command, or None if it fails."""
    try:
        done = subprocess.run(command, input=b"", capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def read_clipboard():
    """The text of the clipboard, or None if it cannot be read."""
    for read, _ in CLIPBOARDS:
        if shutil.which(read[0]):
            text = run(read)
            if text is not None:
                return text
    return None


def clear_clipboard():
    for read, clear in CLIPBOARDS:
        if shutil.which(read[0]) and shutil.which(clear[0]):
            run(clear)


def open_for_user(target):
    """Opens a web page or a text file on the user's screen. False if it did not work."""
    if hasattr(os, "startfile"):
        try:
            os.startfile(target)  # type: ignore[attr-defined]  # Windows only
            return True
        except OSError:
            return False
    text_file = not target.startswith("https://")
    commands = [["open", "-t", target] if text_file else ["open", target], ["wslview", target], ["xdg-open", target]]
    return any(shutil.which(command[0]) and run(command) is not None for command in commands)


def server(text):
    """https://<server>, from whatever address of their IASO the user gives."""
    text = text.strip()
    parts = urllib.parse.urlsplit(text if "://" in text else "https://" + text)
    host = (parts.hostname or "").lower()
    if parts.scheme.lower() != "https" or "@" in parts.netloc or not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", host):
        sys.exit("This is not the address of an IASO server: expected something like https://demo.openiaso.com")
    return "https://" + host + (f":{parts.port}" if parts.port else "")


def write(values):
    """Changes these lines of the file and keeps the others. Only the user can read the file."""
    lines = FILE.read_text(encoding="utf-8-sig").splitlines() if FILE.exists() else []
    for name, value in values.items():
        found = [i for i, line in enumerate(lines) if line.split("=", 1)[0].strip() == name and "=" in line]
        for i in found:
            lines[i] = f"{name}={value}"
        if not found:
            lines.append(f"{name}={value}")
    new = FILE.with_name(FILE.name + ".new")
    new.unlink(missing_ok=True)
    with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as out:
        out.write("\n".join(lines) + "\n")
    os.replace(new, FILE)

    here = pathlib.Path.cwd()
    if any((folder / ".git").exists() for folder in (here, *here.parents)):
        ignore = pathlib.Path(".gitignore")
        text = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
        if FILE.name not in text.split():
            ignore.write_text(text + ("\n" if text and not text.endswith("\n") else "") + FILE.name + "\n", encoding="utf-8")


def has_key():
    return FILE.exists() and bool(re.search(r"^\s*IASO_TOKEN\s*=\s*\S", FILE.read_text(encoding="utf-8-sig"), re.M))


def page_of_key(base):
    # Once the user is logged in, IASO shows only {"token":"..."}
    return base + "/login/?next=/api/apitoken/%3Fformat%3Djson"


class Refused(Exception):
    pass


def ask_iaso(base, key):
    """The profile of the user. Raises Refused if IASO does not accept the key, and stops on any other problem."""
    request = Request(base + "/api/profiles/me/", headers={"Authorization": "Bearer " + key, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            profile = json.loads(response.read())
        profile["user_name"], profile["account"]["name"]
        return profile
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise Refused(f"{base} refused the key (HTTP {e.code}): it probably comes from another IASO server, or is no longer valid.") from e
        sys.exit(f"{base} answered with an error (HTTP {e.code}): try again in a moment.")
    except (OSError, http.client.HTTPException) as e:
        sys.exit(f"Cannot reach {base} ({getattr(e, 'reason', e)}): allow this server in your environment, then try again. If the user "
                 "has just copied the key, it is still in the clipboard: use `save`.")
    except (ValueError, KeyError, TypeError):
        sys.exit(f"{base} does not answer like an IASO server: check the address with the user.")


def show(base, profile):
    """Who is connected, and what is missing for the setup."""
    account = profile["account"]
    print(f"Connected to {base} as {profile['user_name']}, account {account['name']}.")
    modules = {m.get("codename") if isinstance(m, dict) else m for m in account.get("modules") or []}
    missing = [("module", name, part) for name, part in MODULES.items() if name not in modules]
    if not profile.get("is_superuser"):
        missing += [("permission", name, part) for name, part in PERMISSIONS.items() if name not in (profile.get("permissions") or [])]
    for kind, name, part in missing:
        print(f"MISSING {kind} {name}: needed for {part or 'the whole setup'}.")
    if not missing:
        print("Nothing is missing for the setup.")


def check_and_save(base, key):
    profile = ask_iaso(base, key)
    write({"IASO_URL": base, "IASO_TOKEN": key})
    clear_clipboard()
    left = key in (read_clipboard() or "")
    print(f"Key saved in {FILE.resolve()}"
          + (". It is still in the clipboard: ask the user to copy something else." if left else ", and removed from the clipboard."))
    show(base, profile)


def check():
    lines = FILE.read_text(encoding="utf-8-sig").splitlines() if FILE.exists() else []
    values = {name.strip(): value.strip() for name, _, value in (line.partition("=") for line in lines)}
    key = KEY.search(values.get("IASO_TOKEN", ""))
    if not key:
        sys.exit(f"{FILE} holds no key in this folder: use `login`.")
    base = server(values.get("IASO_URL", "").strip("\"'"))
    try:
        show(base, ask_iaso(base, key[0]))
    except Refused as e:
        sys.exit(f"{e} Use `login` to get a new one.")


def login(address):
    base = server(address)
    page = page_of_key(base)
    if read_clipboard() is None or not open_for_user(page):
        sys.exit("The browser or the clipboard of the user cannot be reached from here, probably because of a sandbox. Have the user "
                 f"run this same command themselves (in Claude Code: type ! then the command), or give them this link: {page}")
    print(f"Page opened: {page}\nWaiting until the key is copied...", flush=True)
    refused, reason, end = set(), None, time.monotonic() + WAIT
    while time.monotonic() < end:
        time.sleep(1)
        keys = set(KEY.findall(read_clipboard() or ""))
        if len(keys) == 1 and not keys <= refused:
            try:
                return check_and_save(base, *keys)
            except Refused as e:
                refused, reason = refused | keys, f"{e} Nothing saved."
    sys.exit(reason or f"No key copied after {WAIT} seconds: nothing saved. Ask the user what they see on the page. Once they have copied "
             "it, use `save`.")


def save(address):
    base = server(address)
    text = read_clipboard()
    if text is None:
        sys.exit("The clipboard cannot be read from here, probably because of a sandbox. Have the user run this same command themselves "
                 "(in Claude Code: type ! then the command), or use `file` instead of `save`.")
    keys = set(KEY.findall(text))
    if len(keys) != 1:
        sys.exit("The clipboard holds " + ("several access keys" if keys else "no access key") + ": nothing saved. The user must log in "
                 f"if IASO asks, then copy everything that this page shows: {page_of_key(base)}")
    try:
        check_and_save(base, *keys)
    except Refused as e:
        sys.exit(f"{e} Nothing saved.")


def paste_in_file(address):
    base = server(address)
    if has_key():
        sys.exit(f"{FILE} already holds a key: file left unchanged. Use `check`; to change "
                 "it, use `save`, or `forget` then `file`.")
    write({"IASO_URL": base, "IASO_TOKEN": ""})
    opened = open_for_user(str(FILE.resolve()))
    print(f"{'Opened on the screen of the user' if opened else 'Could not open it from here: ask the user to open it'}: {FILE.resolve()}\n"
          f"They paste the key just after IASO_TOKEN= and save the file. Their key is on this page: {page_of_key(base)}")


def forget():
    if not FILE.exists():
        sys.exit(f"{FILE} is not in this folder.")
    write({"IASO_TOKEN": ""})
    print(f"Key removed from {FILE}.")


def main(args):
    commands = {"login": login, "save": save, "file": paste_in_file}
    if args in (["check"], ["forget"]):
        {"check": check, "forget": forget}[args[0]]()
    elif len(args) == 2 and args[0] in commands:
        commands[args[0]](args[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

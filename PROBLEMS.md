# Problems found in the official ITN campaign kit

Found on 30 and 31 December 2026 while turning the kit into the page and the instructions of this repository (`site/`).
The folder `kit/` holds a corrected copy. The paths in the descriptions are those of the official kit.

- Kit: `iaso-campaign-setup.zip`, from <https://docs.openiaso.com/pages/use_cases/setup_bednet_campaign_with_ai.html>
- IASO source used for the checks: local clone of `BLSQ/iaso`, `develop`, commit `29c6db084` (11 September 2026).
  The servers may run another version.

| #   | Problem                                                            | Effect                                                 | Handled here              |
| --- | ------------------------------------------------------------------ | ------------------------------------------------------ | ------------------------- |
| 1   | The `.sh` scripts have Windows line endings                        | They do not run on macOS or Linux                      | Yes, fixed in `kit/`      |
| 2   | The pinned `pyxform` does not work with Python 3.14                | Every form fails the validation                        | Yes, worked around        |
| 3   | Fixed demo identifiers, although they must be unique on the server | A second demo on the same server is refused            | Yes                       |
| 4   | The documentation imposes `app.openiaso.com`                       | Wrong address for accounts on another server           | Yes, the agent asks       |
| 5   | Adding the campaign apps to an unrestricted user restricts them    | The user no longer sees their other projects or places | Yes                       |
| 6   | `ADAPT:` markers are left in the demo forms                        | Agents see them on the phone                           | Yes                       |
| 7   | The form validation says `OK` for forms that ODK Validate refuses  | A broken form reaches the phones                       | Yes, other script         |
| 8   | The place import links the levels by name only                     | It can change a level of another project               | Yes, by a rule            |
| 9   | The backup stops when the user cannot read the stock               | The rest of the account is not saved                   | Yes, fixed in `kit/`      |
| 10  | Large answers are cut in the sandbox of some agents                | The scripts stop with `IncompleteRead`                 | Yes, fixed in `kit/`      |

Problems 1, 2, 7 and 10 were reproduced. Problems 3, 5, 8 and 9 come from reading the source of IASO and of the kit, and were not
tried on a server. The official kit itself has not been changed.

## 1. The shell scripts have Windows line endings

`scripts/validate_forms.sh` and `scripts/build_mobile_report.sh` use CRLF line endings in the published zip. Bash
stops at the first `set` command:

```text
scripts/validate_forms.sh: line 4: set: pipefail: invalid option name
```

So the forms cannot be validated and the mobile reports cannot be packaged with the kit's commands. The other text
files of the kit have the same line endings, without any effect seen.

**Suggested fix**: publish the scripts with LF line endings, for example with `*.sh text eol=lf` in `.gitattributes`
if the kit is kept in git.

**In this repository**: the text files have LF line endings, and `.gitattributes` keeps them.

## 2. The form validation fails with Python 3.14

`scripts/validate_forms.sh` installs `pyxform==2.0.3`. It looks for Python 3.12 or 3.11, and otherwise uses
`python3`, whatever its version. With Python 3.14.10 and neither of the other two, validation fails:

```text
TypeError: _write_data() missing 1 required positional argument: 'attr'
```

`reference/pitfalls.md` (#13) says that Python 3.12 or older is needed, but the script does not check it. The user sees
a Python error that looks like a problem in the forms.

With `pyxform` 5.0.0 and Python 3.14.10, the 15 forms of the kit convert without error. ODK Validate, which needs Java, was not
run on them (see problem 7).

**Suggested fix**: use a recent `pyxform`, or stop with a clear message when the Python version is not supported.

**In this repository**: the instructions create `kit/.venv` with the current `pyxform`, and use another script (see problem 7).

## 3. The demo identifiers collide between users

`SKILL.md` § 2 proposes `app_id`s like `demo.enum.<year>` in demo mode. The same section says that an `app_id` must be
unique across the server, and the IASO model enforces it (`iaso/models/project.py`, `unique=True`). The second person who
runs the demo on the same server in the same year should therefore be refused.

The same applies to:

- page slugs, such as `campaign-dashboard` in `reference/pages.md` (`iaso/models/pages.py`, `unique=True`);
- usernames, for the test users (`iaso/api/profiles/serializers/update.py`, "Username already exists").

**Suggested fix**: put something specific to the account in these identifiers.

**In this repository**: the instructions add the account id, for example `demo<account id>.enum.<year>`.

## 4. The documentation assumes a single server

Step 3 of the page gives the login link of `app.openiaso.com`, and asks the user to check that `IASO_URL` is
`https://app.openiaso.com`. The account used for this test is on `https://demo.openiaso.com`. With the documented
address, its user would log in to the wrong server.

The [log-in page](https://www.openiaso.com/log-in/) of the IASO website lists three servers: `app.openiaso.com` ("Log in to IASO"),
`iaso.bluesquare.org` ("Project account") and `demo.openiaso.com` ("Demo account"). A demo account is requested with a form.

**Suggested fix**: say which server the sandbox accounts are on, or ask the user for the address they see in their browser.

**In this repository**: the agent asks which of the three servers the user has, or another address. `kit/scripts/connect.py` then opens the page of
their access key on this server, takes the key from the clipboard once they have copied it, checks it with IASO, and writes
`iaso_config.txt`. The user pastes the key in this file only if the clipboard cannot be read. The key is never displayed to the agent.

## 5. Adding the apps to the user's account can restrict it

`SKILL.md` § 9 asks to add the campaign projects and an org unit to the setup user, keeping what they already have. In IASO, an
empty list means "no restriction": a user without projects sees them all (`filter_on_user_projects` in
`iaso/models/project.py`), and a user without org units sees every place (`iaso/models/org_unit.py`). Adding only the
campaign to an empty list would hide everything else from them.

**Suggested fix**: describe this case in `SKILL.md` § 9 and in `reference/pitfalls.md`.

**In this repository**: when a list is empty, the instructions include all the projects of the account and the top org units.

## 6. `ADAPT:` markers stay visible in demo mode

20 cells of the templates start with `ADAPT:` (forms 01, 05, 08 and 10): hints, error messages and choice labels, in English
and French. `SKILL.md` § 5 has them adapted with the user, but its demo mode does not mention them. If the forms are uploaded as
they are, the phone shows texts such as "ADAPT: central warehouse".

**Suggested fix**: write usable default texts, and move the markers to a column that is not displayed.

**In this repository**: in demo mode, the instructions remove the prefix before the upload.

## 7. The form validation says `OK` for some broken forms

`scripts/validate_forms.sh` runs `python -m pyxform.xls2xform` and trusts its exit code. This command exits with 0 when ODK Validate
fails, whether it found an error in the form or could not start because Java is missing. In both cases the script prints `OK`,
without a word about it. Tested with `pyxform` 5.0.0, on a computer without Java. Errors found by `pyxform` itself (unknown question
type, reference to a missing question) are reported correctly.

Example: a test agent wrote `ceiling(${people_count} div 2)` in form 01. The script said `OK`, but this function is not in the ODK
form engine (`XPathFuncExpr.java` of `getodk/javarosa`). The form would be expected to fail on the phone; this was not tried on one.

**Suggested fix**: look for errors in the output of `pyxform` and not only at its exit code, and say when Java is missing.

**In this repository**: `kit/scripts/validate_forms.py` replaces the script. It also checks the names of the functions, which needs no
Java, and refuses the forms that still contain `ADAPT:`.

## 8. The place import links the levels by name only

After an import, `chain_types` in `scripts/iaso.py` finds the org unit types by their name, and sets each one as the sub-type of the
level above. IASO itself identifies a type by its name and its depth. If the account already has a type with the same name for
another project, or at another depth, the script can change that one.

**Suggested fix**: use the name and the depth, among the types of the units just imported.

**In this repository**: the instructions have the column of the file renamed in that case.

## 9. The backup stops when the user cannot read the stock

`iaso.py backup` reads the projects, the forms, then the stock. IASO refuses this to a user without the `iaso_stock_management`
permission (`iaso/api/stocks/views.py`), and the script stops at the first refusal: the pages and the details of the workflows are
not saved. `SKILL.md` § 1 allows an account without stock, and § 3 makes this backup the first step.

**Suggested fix**: skip what cannot be read, and say so.

**In this repository**: `kit/scripts/iaso.py` does that. `connect.py check` also lists the missing rights before anything else.

## 10. Large answers are cut in the sandbox of some agents

Python's `urllib` asks the server to close the connection after each answer. Behind the proxy of the command sandbox of Claude Code
on macOS, the end of the large answers is then lost, and `iaso.py` stops with `IncompleteRead`. Seen with a real account on
`demo.openiaso.com`, and reproduced with public pages of 1.6 and 3.9 MB: 0 success out of 8, against 8 out of 8 when the connection
is kept open. IASO is not the cause.

**Suggested fix**: send `Connection: keep-alive` in `iaso.py` and `serve_page.py`.

**In this repository**: both scripts do that.

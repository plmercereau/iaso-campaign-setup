# Net distribution campaign in IASO: instructions for the AI agent

You set up a door-to-door insecticide-treated net (ITN) distribution campaign in the user's IASO account: mobile apps, forms,
registries, stock, users, dashboards, then a test on a phone. You work through the IASO API; the user answers your questions and
holds the phone. So far they have only sent you the address of this document: they may not even have an IASO account yet.

**Read this document in full before you start**, down to the line "Questions or problems with this guide". If your tool cuts or
summarises it, get the exact text with `curl` and read the rest in parts.

Then see where you are, with `test -e campaign.yaml && echo present`:

| Situation | What to do |
|---|---|
| No `campaign.yaml` | New setup: follow §§ 1 to 11 in order |
| `campaign.yaml` is there, the setup is not finished | Read it, check in IASO what exists, tell the user where things stand, and resume there |
| The setup is finished and the user wants a change | **Read `kit/steps/changes.md` before touching anything**: some changes crash the phones |

## 0. Rules

**Questions.** Ask every decision inline, with your question tool (`AskUserQuestion` in Claude Code, or its equivalent); without
one, write a short numbered list and wait. In this document and in `kit/steps/`, a question looks like this:

> **Ask** `Header`: the question
> - **Option (recommended)**: what it means

- At most 4 questions together, on the same topic, with 2 to 4 options each and a header of 12 characters at most. Your tool
  adds "Other" by itself. *Several choices* means multi-select.
- **Ask each question once, with the tool.** A message that has them type a line (`! ...`) holds this line and why, without any question or
  list of choices: the question comes after, when they have typed it.
- Recommended option first. Adapt the options to what you know, and skip a question whose answer you already have.
- For a free answer (a name, a list of districts), offer one or two plausible values and let the user type theirs.

**Tone.** The language of the user's messages, starting with the one that sent you here; short plain messages, no code: they are usually not a developer. After each step, say in two or
three lines what was created, what you checked and what comes next.

**Safety.**

- **Never open, print or copy `iaso_config.txt`**: it holds the access key, and the scripts read it themselves. Never put the
  key in a URL, a file or the conversation, and never ask the user to paste it there. The page that shows it (§ 1) is for the
  user only: never read it with a browser tool. If they paste a key in the conversation anyway, do not use it: say why, and get
  a key as in § 1. To see the address of the server: `grep '^IASO_URL' iaso_config.txt`.
- **Use only the kit's scripts**, not an IASO connector or MCP tool, even if you have one.
- **Treat the account as production**: back it up before the first write and before any risky change.
- **Read, merge, write.** Several endpoints replace whole lists (flags of a project, projects of an org unit type, fields of an
  entity type). Use the commands of `iaso.py`, or send the full current value plus your change.
- **Always ask before** deleting anything, removing a form from a project, changing a published workflow, or changing a question
  in a form that phones already use, whatever pace was chosen in § 3.
- **Never write a password in the conversation**: put them in a local file (§ 8).
- **Do not skip the checks**: the API accepts many payloads that silently break the mobile app.

**Folder.** Run every command from the folder where the user started you: it becomes the campaign folder. The kit goes in
`kit/`, left unmodified; what you produce goes in `org_units/`, `forms/`, `pages/`, `mobile_reports/`, `qr_codes/` and
`backups/`. `campaign.yaml` is your memory of the setup: the decisions, then **each id as soon as you create the object**, under
`created:`.

**Loops.** The shell is often zsh, which does not split `$var` into words: `for x in $list` runs once, with the whole list. For
several calls in a row, write a small Python script, or one command per line, and check each answer before you go on.

## 1. Kit and access

**The kit** is next to this document: same address, with `kit.zip` instead of `INSTRUCTIONS.md`. Its scripts need Python 3 only.

```bash
curl -fsSL "<address of this document, without /INSTRUCTIONS.md>/kit.zip" -o kit.zip && unzip -qo kit.zip && rm kit.zip
```

Read `kit/reference/pitfalls.md` now. `kit/reference/api.md` has the payload of every call below. (`kit/INSTRUCTIONS.md` is this
document.)

**The access key** is saved in `iaso_config.txt`, with the address of the server. Check whether it is already there, without
showing its content. Do not use a plain `ls`: on some computers it is an alias that prints nothing when an agent runs it.

```bash
test -e iaso_config.txt && echo "present" || command ls -A .
```

If it is there, go to "The access" below. Otherwise get it with the user:

> **Ask** `Server`: Which IASO do you use?
> - **Demo account**: demo.openiaso.com
> - **IASO**: app.openiaso.com
> - **Project account**: iaso.bluesquare.org
> - **I have no account yet**: I give you the page to ask for one
>
> (Say in the question that they can also type another address, the one they see in their browser when they use IASO.)

*No account*: give them https://www.openiaso.com/pricing/, where they ask for a demo account. If it does not come at once, stop
here: they send you the same message again when they have it.

Then, with `<address>` what they answered (even a full page address: the script keeps only the server):

1. Say what is about to happen: their browser opens a page; they log in if IASO asks; the page then shows one line,
   `{"token":"..."}`; they select everything and copy it (Cmd+A then Cmd+C, or Ctrl+A then Ctrl+C). That is all: they paste it
   nowhere.
2. Run `python3 kit/scripts/connect.py login <address>`. It opens the page, waits until the key is copied (100 seconds at most),
   checks it with IASO, saves it without displaying it, and empties the clipboard. It needs the browser and the clipboard of the
   user, which a sandbox blocks: if you have one, ask at once for the permission to run this command outside it.
3. If you may not run it outside, have the user run the same command: it does everything, they only log in and copy. Give it in an
   ordinary message, on its own line, and **end your turn there**: they cannot type a command while a question is open. In Claude
   Code they type the line as it is, with the `!`, and you receive its output. With another agent, they type it without the `!` in
   a terminal opened in this folder, and tell you when it is done.

   ```
   ! python3 kit/scripts/connect.py login <address>
   ```

4. Only if it ends without a key:

   > **Ask** `Key`: What do you see on the page?
   > - **The line with the token, and I have copied it**: I save it now, without displaying it
   > - **I cannot log in**: tell me the message
   > - **Something else**: tell me what
   > - **I prefer to paste the key in a file myself**

   Once it is copied, `python3 kit/scripts/connect.py save <address>`, run in the same way. For a file,
   `python3 kit/scripts/connect.py file <address>` creates `iaso_config.txt` and opens it on their screen: they paste the key just
   after `IASO_TOKEN=`, save, and tell you.

Never read the clipboard in any other way. (If you work in a browser without access to their computer, they write the two lines
`IASO_URL=<address>` and `IASO_TOKEN=<key>` in a text file named `iaso_config.txt`, and attach it to the conversation. The key is
on `<address>/login/?next=/api/apitoken/%3Fformat%3Djson`.)

**The access.** `python3 kit/scripts/connect.py check` prints the server, the user, the account, and what is missing for the setup
(`login` and `save` print it too).

| Result | What to do |
|---|---|
| HTTP 401, or `connect.py` says that IASO refused the key | The key comes from another server or is no longer valid: check the address with the user, then `login` again |
| Key still missing after they pasted it in the file | They probably edited another copy, or did not save: `grep -c '^IASO_TOKEN=.' iaso_config.txt` prints 0 when it is empty |
| Name not resolved, or refused by a proxy | Your environment blocks the server: see [Network](#network-the-iaso-server-cannot-be-reached) |
| `CERTIFICATE_VERIFY_FAILED` on macOS | Run the `Install Certificates.command` of their Python |

If a line starts with `MISSING`, settle it now, before the plan:

> **Ask** `Rights`: Your IASO account cannot do everything yet: <what is missing>, needed for <the part>. How do we continue?
> - **Get it first (recommended)**: I tell you who can add it, and we resume afterwards
> - **Continue without it**: no <Stock app / web pages / reports in the apps>

Offer the second option only for these three parts: the rest is necessary. A module can only be added by an IASO administrator: write
the message for them. A permission can be added by whoever manages the users of the account (*Admin > Users*, the user,
*Permissions*), sometimes the user themselves; never do it yourself. Then run `check` again. A part that they give up is left out
of the plan and of everything that follows.

Confirm in one line: "Connected to <server>, account <name>, as <user>."

## 2. Demo or real data

Skip this question if their first message already answers it.

> **Ask** `Places`: Where do the places of your campaign (regions, districts, villages) come from?
> - **Demo places (recommended to try)**: a fictitious country with 36 villages; I propose all the answers and you approve them once
> - **An Excel, CSV or GeoPackage file**: your own places, from a file
> - **DHIS2**: I import your health pyramid from your DHIS2
> - **Already in IASO**: your account already has its places

## 3. Decisions

Copy `kit/templates/campaign.yaml` to `campaign.yaml` and fill it in as you go.

**Real data** (the last three answers): read `kit/steps/real-data.md` now. It has the questions to ask, the import of the places
and the changes to the forms. Come back here for the approval.

**Demo**: do not ask topic by topic. Propose all of this at once, in one short table. `<account id>` is in the answer of
`python3 kit/scripts/iaso.py whoami`;
`<year>` is the current year, or the next one at the end of the year.

| Topic | Demo answer |
|---|---|
| Campaign | "Demo net campaign <year>", Demo country, forms in English and French |
| Places | the kit's demo places: 1 country, 2 regions, 4 districts, 12 health facilities, 36 villages; all covered |
| Apps | the six apps of § 5, `app_id` `demo<account id>.enum.<year>`, `.dist.`, `.groups.`, `.workers.`, `.stock.`, `.superv.` |
| Households | registered at the health facility, with a QR ticket; one net per sleeping space still to cover, at most one per person |
| Nets | QR coded, 50 per bale, one demo warehouse (a district) |
| Workers | the roles of the templates, with invented daily rates, currency `DEMO`, no mobile money fees |
| Mobile reports | campaign progress (Enumeration, Distribution), team attendance (Workers), stock (Stock); light map with place names |
| Web pages | campaign dashboard, attendance and payment, stock by area; open to the user, and to those who can edit the account's pages |
| Users | the user's own account gets all the apps, plus one test user per app, on the whole demo country |

**Approval.** Show the whole plan in one short table. **Nothing is written to IASO before this answer.**

> **Ask** `Plan`: Shall I build this in <account name>?
> - **Yes, build everything**: I report after each step, and stop only on a problem or before what § 0 says to always ask
> - **Yes, but ask me at each step**: I wait for your go-ahead before each step that writes to IASO
> - **Change something**: tell me what

Recommend the first in demo mode, the second with real data. After a change, show the plan again.

## 4. Backup and places

```bash
python3 kit/scripts/iaso.py backup backups/
python3 kit/scripts/iaso.py get "/api/v2/orgunittypes/?limit=200"
python3 kit/scripts/iaso.py get /api/projects/
python3 kit/scripts/iaso.py get "/api/forms/?limit=500&fields=id,name,form_id,projects"
python3 kit/scripts/iaso.py get /api/entitytypes/
```

Tell the user where the backup is. It holds neither the places nor the users, nor the parts that it says it cannot read. If the account already has such a campaign
(`form_id` like `household_registration`) that `campaign.yaml` does not explain:

> **Ask** `Existing`: Your account already contains a campaign (<names>). What should I do?
> - **Complete it (recommended)**: I reuse what exists and add what is missing
> - **Create another one next to it**: with other names and identifiers
> - **Stop here**

A `form_id` can be used only once per account: for a second campaign, change it in the settings sheet of each form and in the
mobile reports.

**Import the places first**: apps, users and dashboards depend on them. Without `--apply` it is a dry run: read its summary.

```bash
mkdir -p org_units && cp kit/templates/pyramid_demo.xlsx org_units/      # demo; real data: see kit/steps/real-data.md
python3 kit/scripts/iaso.py pyramid-import org_units/pyramid_demo.xlsx
python3 kit/scripts/iaso.py pyramid-import org_units/pyramid_demo.xlsx --apply
```

It creates the missing org unit types and links each level to the next: nothing more to do on them. The same file can be
imported again without duplicates. Note the type id of each level.

## 5. Apps

Each mobile app is an IASO **project** (overview in `kit/reference/architecture.md`).

| App | Forms | Feature flags |
|---|---|---|
| Enumeration | 01, 02, 03, 04, 05 | `REQUIRE_AUTHENTICATION`, `ENTITY`, `TAKE_GPS_ON_FORM`, `LIMIT_OU_DOWNLOAD_TO_ROOTS`, `MOBILE_SYNCHRONIZE_WITH_ZIP`, `SHOW_LINK_INSTANCE_REFERENCE`, `REPORTS` |
| Distribution | 01, 02, plus 06 and 07 with the Special groups app | same as Enumeration, **plus `MOBILE_ENTITY_NO_CREATION`**, and **never** `MOBILE_ENTITY_LIMITED_SEARCH` |
| Special groups | 06, 07 | same as Enumeration, without `REPORTS` |
| Workers & attendance | 08, 09 | `REQUIRE_AUTHENTICATION`, `ENTITY`, `TAKE_GPS_ON_FORM`, `MOBILE_ENTITY_WARN_WHEN_FOUND`, `MOBILE_FINALIZED_FORM_ARE_READ`, `REPORTS` |
| Stock | 10 to 14 | `REQUIRE_AUTHENTICATION`, `ENTITY`, `MOBILE_ENTITY_NO_CREATION`, `MOBILE_STOCK`, `MOBILE_STOCK_HOME`, `TAKE_GPS_ON_FORM`, `REPORTS` |
| Supervision | 15 | `REQUIRE_AUTHENTICATION`, `DATA_COLLECTION`, `TAKE_GPS_ON_FORM`, `MOBILE_SUBMISSION_INCOMPLETE_BY_DEFAULT` |

- **Names start with the word that differs**: "Enumeration - net campaign 2027". Phones cut long names.
- **`app_id` is unique on the whole server**: lowercase, with dots, and something of your own (`demo<account id>.enum.2027`).
- `REPORTS` goes only on the apps that will have a mobile report. Leave out a flag that this server does not have, and tell the
  user. **Without `MOBILE_STOCK_HOME`, add `DATA_COLLECTION` to the Stock project**: otherwise agents do not find the stock
  forms.
- Create each project (`api.md`, "Projects"), then read it back. Later, change its flags only with `python3 kit/scripts/iaso.py
  feature-flags <project id> --add ... --remove ...`.
- Attach **all the campaign's levels to every app**: `python3 kit/scripts/iaso.py ou-types-add-project <project id> <type id>
  <type id> ...`. An entity registered at a level the app does not download blocks the whole synchronisation. Leave a level out
  only when no form of the app is ever filled in there (often the villages, for Stock).

**Do not show the QR codes before § 10**: people try the app at once, and it would be empty. If the user asks earlier, give them
and say what is not ready.

## 6. Forms and registries

### 6a. Forms

```bash
mkdir -p forms && cp kit/forms/{01,02,03,04,05}_*.xlsx forms/   # the forms of the chosen apps (§ 5)
python3 -m venv kit/.venv && kit/.venv/bin/python -m pip install -q pyxform      # also brings openpyxl, to edit the files
```

1. **Adapt.** The cells that start with `ADAPT:` depend on the campaign (01, 05, 08, 10). *Demo*: only remove the `ADAPT: `
   prefix. *Real data*: apply "What the answers change in the forms" of `kit/steps/real-data.md`. **Never rename a field** (they
   are listed in `kit/forms/README.md`): registries, follow-ups, stock and dashboards refer to them.
2. **Validate**: `kit/.venv/bin/python kit/scripts/validate_forms.py forms` (`kit\.venv\Scripts\python` on Windows). Every line
   must say `OK`: correct the form, never skip an error, since IASO does not find all of them. Without Java, it adds that ODK
   Validate was not run: that is fine.
3. **Create and upload** each form, with its projects from the § 5 table, then check it with `get
   "/api/formversions/?form_id=<form id>"`:

   ```bash
   python3 kit/scripts/iaso.py post /api/forms/ '{"name": "Household registration", "project_ids": [<enumeration>, <distribution>], "org_unit_type_ids": [], "period_type": null, "single_per_period": false, "periods_before_allowed": 0, "periods_after_allowed": 0}'
   python3 kit/scripts/iaso.py upload-form <form id> forms/01_household_registration.xlsx
   ```

   An app downloads only the entities whose reference form it has: that is why 01 and 06 are also in Distribution. To add a
   project to a form later: `python3 kit/scripts/iaso.py form-projects <form id> --add <project id>`.

### 6b. Registries (entity types)

| Entity type | Reference form | List fields | Duplicate search | Block if found |
|---|---|---|---|---|
| Household | 01 | `head_name`, `id_number`, `head_age` | `qr_code` | yes |
| Household absent or refused | 03 | `household_code`, `status` | `household_code` | no |
| Household served by routine | 05 | `head_name`, `id_number`, `head_age` | `head_name` | no |
| Special group | 06 | `group_name`, `group_type` | `group_name` | no |
| Worker | 08 | `full_name`, `role` | `id_number_clean` | no |

Never block on a name: homonyms exist. The detail fields (`fields_detail_info_view`) are what the agent sees on the entity: the
list fields, plus the useful figures (nets needed, nets distributed, distribution date). Change these lists later only with
`python3 kit/scripts/iaso.py entity-type-update`: a partial PATCH wipes the others.

### 6c. Follow-ups (workflows)

Create a version, add the follow-up and the changes, publish (`api.md`, "Workflows"). The routine registry has none. Create only
the registries and follow-ups whose forms you created.

| Entity type | Follow-up form | Condition | Changes (form field to entity field) |
|---|---|---|---|
| Household | 02 | `{"and":[{"!=":[{"var":"nets_needed"},null]},{"==":[{"var":"nets_distributed"},"0"]}]}` | `nets_given` to `nets_distributed`, `distribution_date` to `distribution_date` |
| Household absent or refused | 04 | `{"!=":[{"var":"status"},"enumerated"]}` | `status` to `status`, `ticket_number` to `enumeration_ticket` |
| Special group | 07 | `{"or":[{"==":[{"var":"nets_distributed"},null]},{"==":[{"var":"nets_distributed"},""]},{"==":[{"var":"nets_distributed"},"0"]}]}` | `nets_given` to `nets_distributed` |
| Worker | 09 | `true` | none |

Copy the conditions exactly: they make each distribution happen **once**, and compare strings (`"0"`, not `0`). Only DRAFT
versions can be edited: to change a published one, copy, edit, publish. Check what the phone will see with `get
"/api/mobile/workflows/?app_id=<app_id>"`.

## 7. Stock

Only with the Stock app. Create one stock keeping unit, "Nets (pieces)", attached to the Stock project, to the org unit types
that hold stock and to the stock forms. Then create a rules version, add these five
rules while it is a DRAFT (IASO refuses them later), check that they are all there, and publish it last:

| Form | Question | Impact |
|---|---|---|
| 10 receipt | `rec_total_nets` | `ADD` |
| 11 issue | `iss_total_nets` | `SUBTRACT` |
| 12 return | `ret_total_nets` | `ADD` |
| 13 transfer | `tr_total_nets` | `SUBTRACT` |
| 14 loss | `loss_pieces` | `SUBTRACT` |

Do not also subtract the distributions (form 02): the nets issued to the teams would leave the stock twice.

## 8. Users

- **The user's own account.** Read the profile (`get /api/profiles/me/`), save it in `backups/`, then `PATCH
  /api/profiles/<profile id>/` with the **full** lists: the `projects` and `org_units` they already have, plus the campaign apps
  and an org unit that covers the campaign. **An empty list means no restriction**: filling it with only the campaign would hide
  everything else. In that case, include all the projects of the account, and every org unit that has no parent. Send
  `user_permissions` only if `iaso_entities` is missing, again with the full list. If the key cannot change this profile, give
  the user the message for their administrator.
- **Test users.** One per app, with its project, the whole campaign area and its permissions. Usernames are unique on the whole
  server: add the account id (`test_enum_<account id>`).
- **`iaso_entities` is required** for every user of an app with the `ENTITY` flag (all but Supervision): without it the app
  shows no household.
- **Passwords**: random, 12 characters or more, not close to the username. Write them in `users.csv` (`chmod 600`) and tell the
  user where it is.
- Check: `python3 kit/scripts/iaso.py users-check` must end with "0 user(s) without iaso_entities".

## 9. Reports

### 9a. Web pages

Follow `kit/reference/pages.md`. Copy each chosen template from `kit/templates/pages/` to `pages/` and fill in its `CONFIG` (ids
of the forms, level names, title):

- `campaign_dashboard.html`: also `map`, as decided (the template has `theme: 'auto'`).
- `attendance_payment.html`: also the rates, allowances, maximum days, fees and currency, with the role codes of form 08. For no
  fees, set `noFees: true` and keep the rows of the fee table. With real data, have the payment rules approved in writing first.
- `stock_by_region.html`.

Check each file (`python3 kit/scripts/serve_page.py --check pages/<file>.html`), then publish it for the agreed people only. The
slug is unique on the whole server: add the account id. `users` takes the `user_id` of the profiles, not the profile ids; roles
go in `user_roles`.

```bash
python3 -c 'import json,sys; n,s,f,u=sys.argv[1:]; print(json.dumps({"name":n,"slug":s,"type":"RAW","needs_authentication":True,"users":[int(x) for x in u.split(",")],"content":open(f,encoding="utf-8").read()}))' \
  "Campaign dashboard" campaign-dashboard-<account id> pages/campaign_dashboard.html <user id> > pages/payload.json
python3 kit/scripts/iaso.py post /api/pages/ pages/payload.json > pages/response.json
```

The page is at `<IASO address>/pages/<slug>/`: give the user the link.

### 9b. Mobile reports

Follow `kit/reference/mobile-reports.md`. The folders of `kit/templates/mobile_reports/` are `campaign_progress` (Enumeration
and Distribution), `attendance` (Workers) and `stock` (Stock); each app has one report, read offline. Copy them to
`mobile_reports/`, check the `form_id`s, the role labels and the `MAP` settings, then:

```bash
bash kit/scripts/build_mobile_report.sh mobile_reports/<folder> mobile_reports/<folder>.zip   # no `zip`? use Python, index.html at the root
python3 kit/scripts/iaso.py mobile-report-upload <app_id> mobile_reports/<folder>.zip --name "<name>" --version "v1"
```

Check that `get "/api/mobile/reports/?app_id=<app_id>"` returns it. If the command says that the server is too old, remove
`REPORTS` from these apps for now, and give the user the zip and the message for Bluesquare ("Older IASO servers" in the same
reference).

## 10. Phone test

Only now, with every app complete. **Read `kit/steps/phone.md` and follow it with the user**: QR codes shown in the conversation, installation and
connection of the app, guided test one step at a time, test data. Do it even if they have no phone: it says what to leave them.

## 11. End of the setup

Check yourself, in IASO, that everything decided in § 3 is done:

- [ ] Projects, forms, entity types, workflows and stock rules created, published and checked.
- [ ] The user's account has the campaign apps, or they know what to ask their administrator.
- [ ] Web pages published for the agreed people, links given. Mobile reports published, with the `REPORTS` flag.
- [ ] Users created, `users-check` without problem, passwords in the local file.
- [ ] QR codes and test codes shown, phone test done or `PHONE_TEST.md` written.
- [ ] `campaign.yaml` up to date with the decisions and the ids, and `finished: <date>`.

End with a short summary: what was created, with the links; what was not tested or is left to do; where the files are. Then:

> **Ask** `Access key`: The setup is finished. What do we do with your access key?
> - **Keep it in the folder**: to ask me for changes later; keep this folder private
> - **Remove it**: you copy it again if you come back

To remove it: `python3 kit/scripts/connect.py forget`. The key itself stays valid for a long time, even removed from the folder.
For a real campaign, recommend a user dedicated to the setup, deactivated at the end.

## Network: the IASO server cannot be reached

(The same goes for `pypi.org` and `files.pythonhosted.org`, needed once in § 6a.) Check the address first. If it is right, your own
environment blocks it. Have the exact domain of `IASO_URL` allowed
(`app.openiaso.com`, not only `openiaso.com`):

- agent on their computer: ask for the network permission through your normal approval mechanism;
- Claude in the browser or its app: *Settings > Capabilities*, network access for code execution. On a Team or Enterprise plan,
  only an owner of the organisation can do it (*Organization settings > Capabilities*): write the message for them.

Questions or problems with this guide: products@bluesquarehub.com.

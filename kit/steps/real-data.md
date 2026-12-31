# Real data: questions, places and forms

Read this when the places are not the demo ones (INSTRUCTIONS.md, § 2). Ask in rounds, and note each answer in `campaign.yaml` before the next
round. Everything here is preparation: **nothing is written to IASO before the approval of the plan** (INSTRUCTIONS.md, § 3).

Contents: Round 1 places | Round 2 campaign | Round 3 apps and households | Round 4 reports | Round 5 users | Import of the places | What the answers
change in the forms

## Round 1: the places

**Excel, CSV or GeoPackage file**

> **Ask** `File`: Is your file ready?
> - **Yes, it is ready**: tell me its name, or put it in this folder
> - **I need the template**: I put an Excel template here, you fill in one row per village or health facility

- The template is `kit/templates/pyramid_template.xlsx`: one column per level from the top, which they rename to their own level names, and optional
  `latitude`, `longitude` (decimal degrees) and `code` columns. A GeoPackage must be in the IASO format, for example exported from IASO.
- **As soon as you have the file**, copy it to `org_units/` and do the dry run (it sends nothing):
  `python3 kit/scripts/iaso.py pyramid-import org_units/<file>`. It stops at the first problem, so read the whole file yourself too: empty levels, codes used
  twice, latitude and longitude swapped. Ask about all the problems together, correct the copy, and run it again until it passes.
- **Levels are matched by name.** If a column has the name of an org unit type that already exists at another depth or for another project, rename the
  column in the copy ("Campaign province") and tell the user: the import could change that type.

**DHIS2.** Check that `DHIS2_MAPPING` is in the modules. The user enters the DHIS2 address, login and password **in IASO, never in the conversation**:
*Admin > Data Sources > Data Sources list*, edit the account's source (gear icon), fill in *DHIS2 name*, *url*, *login*, *password*, click *Test settings*, then
save. Advise a DHIS2 login that can only read.

> **Ask** `DHIS2`: Are the DHIS2 settings saved in IASO?
> - **Yes, and the test works**
> - **The test fails**: tell me the message
> - **I do not see the DHIS2 fields**: the account lacks the DHIS2 mapping module

**File or DHIS2, when the account already has places** (first commands of INSTRUCTIONS.md, § 4): the import cannot merge them with places created
another way.

> **Ask** `Old places`: Your account already has places (<names>). What should I do with them?
> - **Leave them alone (recommended)**: I import yours next to them; a place that is in both appears twice
> - **Use them instead**: I import nothing, and the campaign uses the places already in IASO

## Round 2: the campaign

> **Ask** `Name`: What is the campaign called, and in which country? (free answer)
>
> **Ask** `Languages`: In which languages should the forms be? (*several choices*)
> - **English** / **French**: ready in the templates
> - Another one: I translate the labels and you check them
>
> **Ask** `Area`: Which districts are covered?
> - **All of them** / **Some districts**: give me their names
>
> **Ask** `Level`: At which level are households registered?
> - **Health facility** / **Village**

## Round 3: apps and households

> **Ask** `Apps`: Which mobile apps do you need?
> - **All six (recommended)**: enumeration, distribution, special groups, workers, stock, supervision
> - **Households only**: enumeration and distribution
> - **Households and stock**: enumeration, distribution, stock
>
> **Ask** `Net rule`: How many nets does a household receive?
> - **One per sleeping space still to cover (recommended)**: at most one per person
> - **Another rule**: describe it, I adapt the form
>
> **Ask** `QR codes`: What carries a QR code? (*several choices*)
> - **Household tickets** / **Nets** / **Bales**
>
> **Ask** `Bale size`: How many nets are in a bale?
> - **50** / **100**

The forms also need these two answers:

> **Ask** `Phone format`: What do the households' phone numbers look like?
> - **<usual format of the country>** / **Any number**: the form does not check them
>
> **Ask** `Routine`: Some households already got nets at a health facility (antenatal visit, vaccination). Which years can the agent choose?
> - **<last year> and <this year> (recommended)** / **Other years**

Only with the matching app:

> **Ask** `Groups`: How are special groups (prisons, camps, boarding schools) known?
> - **Registered in the field (recommended)** / **From an existing list**: give me the file
>
> **Ask** `Attendance`: Who validates the workers' days?
> - **Head of the health facility** / **District supervisor**
>
> **Ask** `Warehouses`: Where is stock held?
> - **Districts and health facilities (recommended)** / **Districts only** / **Health facilities only**

With Workers, also ask for the roles and daily rates, the currency, any one-off allowance and mobile money fees. With Stock, ask for the list of warehouses
and who supplies them (the receipt form lists the suppliers). A file is easiest.

## Round 4: reports

Default reports in the apps: campaign progress with a map of the households (Enumeration, Distribution), team attendance (Workers), stock (Stock), none for
Special groups and Supervision.

> **Ask** `App reports`: Do these reports in the apps suit you?
> - **Yes, all of them (recommended)** / **Fewer**: tell me which ones
>
> **Ask** `Map`: How should the map of households look (mobile progress report and web dashboard)?
> - **Light base map with place names (recommended)**: needs a network for the background only
> - **Dark base map with place names**
> - **No base map**: households and place names on a plain background, always works offline
> - **No map**
>
> **Ask** `Web pages`: Which pages do you want in IASO? (*several choices*)
> - **Campaign dashboard** / **Attendance and payment** / **Stock by area**
>
> **Ask** `Page access`: Who can open these pages?
> - **Only me for now (recommended)** / **People I name**: usernames or IASO roles, page by page

Whatever the answer, everyone in the account with the `iaso_page_write` permission can open them: tell the user. The payment page shows phone and ID
numbers: only the people who prepare payments should open it.

## Round 5: users

> **Ask** `Test users`: Do you want test users for the apps?
> - **One per app (recommended)** / **One for all the apps** / **None**
>
> **Ask** `My account`: Should I add the apps to your own account? You can then switch between them on one phone.
> - **Yes, all of them (recommended)** / **Some of them** / **No**
>
> **Ask** `Agents`: Do you already have the list of the field agents?
> - **Not yet**: I leave an `agents.csv` to fill in / **Yes**: give me the file (name, app, working area)

Each agent gets their own account, with only their app and their area. For dozens of agents, prepare the CSV for the bulk import of the web interface
(*Users > Import*, column `permissions`: `iaso_entities`).

**Now go back to INSTRUCTIONS.md, § 3, "Approval".** What follows is for §§ 4 and 6.

## Import of the places (INSTRUCTIONS.md, § 4)

After the approval and the backup:

```bash
python3 kit/scripts/iaso.py pyramid-import org_units/<file> --apply      # a file
python3 kit/scripts/iaso.py pyramid-dhis2                                # DHIS2: dry run, then again with --apply
```

DHIS2 imports all the levels and names the types after them; when IASO already has places, only the missing units are added. With places already in IASO, there is
nothing to import. Then find the covered districts (whole path in single quotes):

```bash
python3 kit/scripts/iaso.py get '/api/orgunits/?searches=[{"search":"<name>","validation_status":"VALID","orgUnitTypeId":"<district type id>"}]&limit=20&page=1'
```

## What the answers change in the forms (INSTRUCTIONS.md, § 6a)

| Answer | Form | What to change |
|---|---|---|
| Phone format | 01, 05, 08 | the constraint and its messages |
| Routine years | 05 | the labels of the choices `year_1` and `year_2` |
| Suppliers | 10 | the choices of `source_list` |
| Bale size | 10 to 14 | the calculation of `bale_size` |
| Roles | 08 | the choices of the role; the payment page uses the same codes |
| Another net rule | 01 | the calculation of `nets_needed`. The app has no function to round up: one net for 2 people is `int((${people_count} + 1) div 2)`. If the rule no longer uses the sleeping spaces, ask whether to remove those questions from 01 (also from `summary_note`) and 05 |
| Nets without QR code | 02 | replace the repeat `net_scans` by an integer question `nets_given` (from 1 to `expected_nets`), and set `nets_scanned` and `nets_not_scanned` to 0. Remove "scanned" from the campaign dashboard |
| Bales without QR code | 10 to 13 | remove the question `..._scan` and the repeat `..._scans`: the quantities are already typed |
| Languages | all | `label::<Language> (<code>)`, hint and message columns in every sheet; delete those of a language not chosen; set `default_language` in the settings sheet |

- Ask about any `ADAPT:` cell that is left.
- Settle the labels and the default language now: phones keep the labels of the first synchronisation.
- If the agents do not read English, also translate the names of the apps, forms, entity types and stock unit, and the texts of the mobile reports (their
  templates are in English only).

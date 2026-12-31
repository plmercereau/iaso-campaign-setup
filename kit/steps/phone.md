# Phone test

Read this once every app is complete (INSTRUCTIONS.md, § 10). Do it **with** the user, one step at a time.

## A. QR codes

```bash
python3 kit/scripts/iaso.py qr-codes <project id> <project id> ... --out qr_codes
```

It writes one image per code (`play_store_iaso_qr.png`, `qr_<app_id>.png` for each app, the test codes such as `ticket_900001.png`), and two pages with
all of them: `qr_codes.html` (installation and apps) and `test_qr_codes.png`. For each code, it prints the path of the image and a web link.
Do not show anything yet: go to B.

**To show a code**, when a step below says so: only the one it needs, always as an image **and** as a link, since not every terminal shows images.

1. The image. In Claude Code, open it with `Read`: the user sees it above your next message. With another agent, put it in the message as a Markdown image with
   its full path, or use the tool that sends a file to the user if you have one.
2. The message: what to do with the code, then the web link that `qr-codes` printed, as it is, alone on the last line. Never a link to the file: a click would
   show its folder. The link of an app opens on the IASO server, in the browser where they are logged in:

   > Scan this code with the camera of the phone: it opens IASO in the Play Store. If you do not see it above, open this link:
   > https://plmercereau.github.io/iaso-campaign-setup/codes/play_store_iaso_qr.png

3. The question of the step.

If the link of an app says that they are not authenticated, have them log in to IASO in the same browser, then open it again. **If neither works**, open `qr_codes/qr_codes.html` or `qr_codes/test_qr_codes.png` on their screen (`open`, `xdg-open` or `start`), and keep to these pages for the
next codes. If a sandbox blocks this, have them type `! open qr_codes/qr_codes.html qr_codes/test_qr_codes.png` (without the `!` in a terminal), in an ordinary
message that ends your turn.

## B. The phone

> **Ask** `Phone`: Do you have an Android phone at hand for the test?
> - **Yes, with the IASO app**: we connect it to your campaign
> - **Yes, but without the app**: I help you install it
> - **No Android phone**: the app does not exist for iPhone; I give you the other ways
> - **Later**: I leave you everything needed for the test

- **With the app**: go to D. **Without the app**: go to C.
- **No Android phone**: propose to borrow one, or to send `qr_codes.html` to a colleague who has one (with a test user, never the user's own password). A user
  at ease with technical tools can use the Android Studio emulator with a Google Play image, and *Manual setup* instead of the QR code. Meanwhile, show them
  the result on the web: *Admin > Projects*, the forms, the pages. Then do as for *Later*.
- **Later**: write `PHONE_TEST.md` with C, D and E adapted to this campaign (addresses, `app_id`s, usernames, no password), then go to INSTRUCTIONS.md, § 11.

## C. Install the app

1. **Show the code** `play_store_iaso_qr.png`. They scan it with the camera of the phone. It opens
   [IASO on Google Play](https://play.google.com/store/apps/details?id=com.bluesquarehub.iaso). Or search for "IASO", by Bluesquare, in the Play Store.
2. Tap *Install*, then *Open*.

> **Ask** `Install`: Is IASO open on the phone?
> - **Yes**
> - **A problem with the code**: I cannot open it, or it does not scan
> - **It does not install**: tell me the message

If the code does not scan, give them the address of the Play Store above, to type on the phone or to send to it. If it does not install: the app needs Android 6 or later, some free storage, and a Google account in the Play Store.

## D. Connect the app to the campaign

1. **Show the code** of the **Enumeration** app. In the app, they choose to **scan a QR code**, and scan it.
2. Accept the permissions (camera, location).
3. Log in with their own IASO username and password, the same as on the web (not a test user).
4. Wait for the first synchronisation to finish. It needs a network.

> **Ask** `Connection`: What do you see on the phone?
> - **The Enumeration home screen**
> - **A problem with the code**: I cannot open it, or the app does not accept it
> - **An error**: the login is refused, or the synchronisation stops: tell me the message and the step

| Problem | What to do |
|---|---|
| QR code not accepted | *Manual setup* in the app: type the address of the server (`IASO_URL`) and the `app_id` |
| Login refused | Test the same login on the web. Check that the profile has this project (`users-check`) |
| Error at the step "Entities" | An entity is registered at a level this app does not download: `kit/reference/pitfalls.md` #6 |
| Empty app, no place | The profile has no org unit in the campaign area, or the levels are not attached to the project (INSTRUCTIONS.md, § 5) |

## E. Guided test, app by app

A new campaign has no data, so most screens are empty: this test fills them. Propose only the apps that were created.

> **Ask** `Test`: Which test do you want to do?
> - **The essentials (recommended)**: steps 1 to 6, register a household, then give it its nets
> - **All the apps**: also special groups, workers, stock and reports

**Adapt the steps to the decisions**: net rule, what has a QR code, bale size, language of the app. Give **one step at a time**: what to do, then what they
should see. **Show the code** of the step when it has one.
A step with several codes is split: one code, one message, one question, so that they never scan the wrong one. After each step:

> **Ask** `Result`: <what they should see>?
> - **Yes** / **No, something else**: tell me what you see / **A problem with the code** (steps with a code) / **Skip this step**

After each synchronisation, check yourself that the data arrived (`get "/api/instances/?form_ids=<form id>&limit=10"`): it often explains a "no". If they say that it is
sent but nothing has arrived, have them send again once, then go on, and say in the final summary that this step is not confirmed. The names of
the buttons can vary with the version of the app.

| # | App | What to do | What they should see |
|---|---|---|---|
| 1 | Enumeration | Register a household: scan **ticket 900001**, any name, 4 people, 2 sleeping spaces to cover | The form fills in the ticket and shows 2 nets needed |
| 2 | Enumeration | Register a second one: **ticket 900002**, 5 people, 3 sleeping spaces | 3 nets needed |
| 3 | Enumeration | Register an absent household (*Household absent or refusing*) | A short code to write on the door; the app offers a revisit |
| 4 | Enumeration | *Send Finalized Forms*, *Send to server*, then *More options > Refresh data* | Both households are listed, each with *Net distribution* |
| 5 | Enumeration | On the search screen, scan **ticket 900001** again | The app refuses to register it twice. It compares only with the households already on the phone: that is why step 4 comes first |
| 6 | Distribution | Four codes, in this order: the **Distribution app** (then refresh), **ticket 900001** to find the household, **NET-TEST-01** and **NET-TEST-02** to hand over the nets | 2 nets out of 2; after sending, the distribution is no longer offered |
| 7 | Distribution | Look for a button to create a household | There is none: only enumerated households are served |
| 8 | Special groups | Register "Hope orphanage", 20 nets planned, then its distribution | The distribution is offered once |
| 9 | Workers | Register a worker (8-digit phone in the templates, ID number with digits only), then one day of attendance, validated | The worker is listed, with the day recorded |
| 10 | Stock | Choose the store. Receipt of 2 bales, scanning **BALE-TEST-01** and **-02**, then issue of 1 bale | Balance: 100, then 50 |
| 11 | Reports | Send, refresh, then open the *Report* button of each app | 2 households, 1 absent, 2 nets given; stock 50 |
| 12 | Reports | Open the map with a network, then in airplane mode | Households and place names stay visible without network |

- **To switch apps**: with several projects on their account, the user can switch between them in the app. Otherwise show the code of the other app, or they change
  the App ID in *More options*, after sending everything.
- **Where the stock forms are**: on the home screen with `MOBILE_STOCK_HOME` (app 3.0.5 or later), otherwise in the *Data collection* tab, after choosing the
  store. Without either: *Entities > Update stocks >* the store *> Edit*.
- **A problem you cannot explain**: read `kit/reference/pitfalls.md` again before changing anything, and ask for the version of the app (*More options > About*).

Then show the same data on the web: submissions, registries, and the campaign dashboard with its first figures.

**With real data**, before the training, also check on a phone with test users: absent household, revisit, enumerated, and the revisit is no longer offered; the
household ticket scanned as a net is refused; every report shows the right figures.

## F. Test data

> **Ask** `Test data`: What should I do with the test data?
> - **Keep it**: useful to show the demo (recommended in demo mode)
> - **Delete it**: necessary before a real campaign, otherwise it counts in the dashboards and payments

To delete: list the test entities and submissions, have the list confirmed, then `delete /api/entities/<id>/` for each entity (its submissions go with it),
`delete /api/instances/<id>/` for the submissions without an entity (stock, supervision), and the test users.

Then go to INSTRUCTIONS.md, § 11.

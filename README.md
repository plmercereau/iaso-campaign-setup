# Net distribution campaign in IASO with an AI agent

A page and instructions that let an AI agent, such as Claude Code or Codex, set up an insecticide-treated net campaign in
[IASO](https://www.openiaso.com/) with its user: apps, forms, registries, stock, users, reports, and the test on an Android phone.

## Use it

Open <https://plmercereau.github.io/iaso-campaign-setup/> and send the message shown there to your agent, in an empty folder.

The agent must work on your computer and be able to run commands. Your access key stays in `iaso_config.txt`, in the folder where
the agent works. Never commit this file or paste the key in a conversation.

## What is in this repository

| Path | Content |
|---|---|
| `site/index.html` | The page, with the message to copy |
| `site/INSTRUCTIONS.md` | What the agent follows, from the access key to the test on the phone |
| `kit/` | What the agent downloads as `kit.zip`: forms, templates, scripts, references |
| `build.sh` | Builds the published site in `_site/`, with `kit.zip` |
| `PROBLEMS.md` | Problems found in the official kit, and how they are handled here |

## Change it

Edit the files in `site/` or `kit/` and push. A GitHub action zips the kit on each push, and publishes the site from `main`.
If the site moves to another address, change `SITE` in `kit/scripts/iaso.py`.
To try a change first, run `bash build.sh` and give your agent the path of `_site/INSTRUCTIONS.md`.

## Origin

The forms, templates, references and most of the scripts come from the kit that Bluesquare publishes with
[its guide](https://docs.openiaso.com/pages/use_cases/setup_bednet_campaign_with_ai.html), with the corrections listed in
`PROBLEMS.md`. MapLibre GL JS has its own licence, next to its files.

# Changes to a campaign that is already set up

Changing a campaign in use is riskier than creating it. Before anything: the rules of INSTRUCTIONS.md, § 0, `campaign.yaml` (the decisions and the ids),
`kit/reference/pitfalls.md`, and a new backup (`python3 kit/scripts/iaso.py backup backups/`).

- **Never remove a question, or change its type,** in the reference form of an entity (01, 03, 05, 06, 08): the app crashes when it opens the entities. Hide it
  instead: `false()` in its `relevant` column. Its value is then no longer saved, so check first that nothing uses it: the other sheets and forms, the
  follow-ups, the fields of the entity type, and `grep -rl '<question>' pages mobile_reports`.
- **Never remove a form from a project** that phones already use, whichever form it is. Leave it there, and have the agents told to ignore it; a new
  project without it is for the next campaign.
- If the user asks for one of these two removals, even in a hurry, do not do it: say what would happen to the phones, and offer the safe way.
- Adding a question, changing a label or a constraint, or adding a choice is safe.

**How to change**

- *A form*: start from the deployed file in `forms/`, not from the template in `kit/`. Validate it (INSTRUCTIONS.md, § 6a), then send it to the **same** form:
  `python3 kit/scripts/iaso.py upload-form <form id> forms/<file>.xlsx`.
- *A published workflow*: copy the version, edit the copy, publish it.
- *A web page*: read it again first, since someone may have edited it in IASO, and keep the previous version in a file.
- *A mobile report*: each upload is a new version, and `mobile-report-publish` goes back to an earlier one.

Explain the effect on the phones already in the field, and have each change approved, whatever the hurry. Then update `campaign.yaml`.

A branded app (own name and icon) is a separate build: the user should ask Bluesquare.

# Conventions

See README.md for the layout and commands.

- **Every fact has a source.** The database refuses a figure, history line or sermon fact without one. Prefer primary or scholarly sources; do not cite Wikipedia.
- **When sources disagree, show both** and say so. Do not average them.
- **News needs a human reviewer.** Stories load as drafts, and the database refuses a published story with no reviewer. Do not add a way around this, including for AI translations.
- **Protect people.** In news about persecution or violence, leave out names of victims and villages, and anything that could identify a believer at risk.
- **Summarise and link.** Never copy an article's text.
- **Check the licence before adding data**, and record it under `terms` in `sources.json`. Joshua Project bars revenue-generating use and large-scale republishing without permission, so its figures are not used here.
- **This repository is public.** No secrets, private contacts or unpublished sensitive reports.
- **No silent English.** Text missing in a language is left out, not shown in English.
- Use logical CSS (`margin-inline-start`, not `margin-left`) so right-to-left languages work.
- `frontend/local-plugins/` is a vendored MIT-licensed plugin copied from Ochorus. Do not edit it.
- **Photos need credit, a licence that allows resizing and reuse, and care.** Never show an identifiable person where being known as a Christian is dangerous.
- **Keep colour quiet.** No large blocks of strong colour; the owner dislikes bold colours.
- **No thin pages in Google.** A country page is `noindex` and off the sitemap until its content file says `"finished": true` for that language. Set that only when a person has reviewed the page and asked for it. Never block unfinished pages in `robots.txt`: a crawler that cannot read a page cannot see its `noindex`.

# Church Observer

Christian news, data and history, country by country. English first, then many languages.

- `backend/`: Django and Django REST Framework. The public API only reads, apart from the email sign-up; editing happens in the Django admin.
- `frontend/`: SvelteKit. Pages are rendered when asked for, so published news appears without a rebuild.
- `render.yaml`: the API, the website and a Postgres database on Render.

## Run it

Needs [uv](https://docs.astral.sh/uv/) and Node 22.

```bash
cd backend
export DJANGO_DEBUG=true          # uses SQLite
uv sync
uv run python manage.py release   # migrations, then content
uv run python manage.py createsuperuser
uv run python manage.py runserver 8000
```

```bash
cd frontend                       # in a second terminal
npm install
npm run dev
```

The site is at http://localhost:5173 and the admin at http://localhost:8000/admin/.

## Test it

```bash
cd backend && uv run python manage.py test
cd frontend && npm run lint && npm run check
cd frontend && npx playwright install chromium && npm run test:e2e   # with the API running
```

## Content

Files in `backend/content/` load on every deploy.

- `sources.json`: every source, with what its publisher lets us do.
- `countries/<slug>.json`: figures, and the text for each language. The file is the truth: edits made to these in the admin are replaced on the next deploy.
  - **Search engines:** a country page stays out of Google until its language block has `"finished": true`. Until then the page carries a `noindex` tag and is left out of the sitemap. Set it only once a person has reviewed the page and it has a real history to read. Finish pages a few at a time.
- `photos/<slug>.json`: a country's photos in order, each with its credit and licence. The first one leads the page. `photos/home.json` is the home page slideshow. The files are `frontend/static/photos/<slug>/<file>-800.webp` and `-1600.webp`. To make them from full-size photos and a `photos.json` list, run `uv run scripts/import_photos.py <folder> <slug>`.
- `news/<key>.json`: draft stories. Each is loaded once and then belongs to the editors. To publish, select it in the admin and choose "I have reviewed these: publish them".
- `search.json`: for each language, the words search ignores and the words it treats as alike.

Give each country `"other_names"` in its file ("Kenyan", "DRC"), so search recognises them.

To add a language: add it to `frontend/project.inlang/settings.json`, translate `frontend/messages/en.json`, and add its text to the country files and `search.json`. A country with no text in a language does not appear in that language.

## Daily prayer by email

Readers sign up on the Pray page and confirm from a link we email them. [Resend](https://resend.com) keeps the list, sends the prayer and handles unsubscribing; our database holds no addresses. The sign-up form stays hidden until both of the first two settings are on the API service:

- `RESEND_API_KEY`: a key with full access. Sending access alone can't add readers to the list.
- `RESEND_SEGMENT_ID`: the list, called a segment at Resend.
- `EMAIL_FROM`: optional. The default is `Church Observer <prayer@church.observer>`, and its domain must be verified at Resend.
- `EMAIL_POSTAL_ADDRESS`: optional, shown at the foot of each prayer. Many countries require one in emails to a list.

`python manage.py send_prayer` sends today's prayer, by the UTC calendar, and only once however often it runs. Run it daily from a Render cron job. `--preview` prints the email and sends nothing; `--to you@example.org` sends it to one address as a test.

Keep the API at one process: the limits on sign-up emails are counted in its memory. When Resend is on a paid plan, raise `CONFIRMATIONS_A_DAY` in `backend/atlas/emails.py`.

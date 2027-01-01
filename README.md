# Church Observer

Christian news, data and history, country by country. English first, then many languages.

- `backend/`: Django and Django REST Framework. The public API only reads, apart from the email sign-ups and reports of mistakes; editing happens in the Django admin.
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

`e2e/accessibility.spec.ts` checks every kind of page, in light and dark, against the WCAG 2.2 AA rules a program can judge. Add each new kind of page to its list. It can't judge words over a photo, so look at those yourself.

## Content

Files in `backend/content/` load on every deploy.

- `sources.json`: every source, with what its publisher lets us do.
- `countries/<slug>.json`: figures, and the text for each language. The file is the truth: edits made to these in the admin are replaced on the next deploy.
  - **Search engines:** a country page stays out of Google until its language block has `"finished": true`. Until then the page carries a `noindex` tag and is left out of the sitemap. Set it only once a person has reviewed the page and it has a real history to read. Finish pages a few at a time.
  - **Churchgoing:** `weekly_churchgoers` is the share of all Christians in the country who say they go to church every week, so give it only from a survey that reports Christians on their own, never the share of all adults. Where a survey gives only one tradition, use `weekly_orthodox` or `weekly_catholics`. A country with none says that we have no reliable figure.
  - **Mission moments:** add `"moment": { "prayer": 4, "photo": "file-name" }` to a fact that a pastor could show in a service. It names the prayer to go with it (0 is Sunday's) and one of the country's own photos. The fact then takes its turn at `/mission-moment`, which gives each Sunday one country, and gets a slide in the country's pack. Mark about four a country. Choose a photo that still makes sense cropped to a tall shape, with no adverts and nobody whose face is the subject.
  - **History lines:** write them oldest first. Topic pages mix countries on one timeline, and a date with no number, such as "Soviet years", takes its place from the line before it.
  - **The church today:** `"state"` is a list of lines such as `{ "aspect": "growth", "text": "…", "sources": ["key"] }`, shown on the country page under four headings: `churches` (main churches), `growth` (growth or decline), `challenges` and `hope` (signs of hope). Say when a figure is from, and where sources disagree give both. A country without it simply has no such section.
- `histories/<slug>.json`: the country's history page at `/countries/<slug>/history`, for each language: a summary, chapters of short passages, and people to know. Every passage lists one or more sources by their key in `sources.json`. The page follows the country's `"finished"` switch. Its timeline is the `history` list in the country file. A chapter may have a `"photo"`: one of the country’s own by its file name, or a picture from the archive such as `archive/ezana-stone`. Use only one that truly belongs to that part of the story.
- `guides/<name>.json`: a guide to the world church at `/guides/<name>`. Its `kind` is `start` (the newcomer's guide), `tradition`, `question`, `stories` (its people and movements), `practical` (advice for churches), `flagship` (a long, illustrated one) or `compare` (traditions side by side), and `photo` borrows a photo we hold, such as `ghana/kumasi-wesley` or `home/vietnam-mass`: only one that truly shows that tradition. For each language it has a title, a summary (for a question, the short answer) and sections of short passages, each with one or more sources. In a guide to people or movements each passage can have a `name` and a `when`, shown as its heading. Name a living person only for public work that their own church has reported. A section may have a `photo` too, and a `chart`: a title, a unit, a source and rows of label and number. It may have a `map`, which is a title, a source and the slugs of the countries to pick out, and a `table` of `columns` and `rows`, where every row has a `name` and one sourced cell for each column. A named passage may have a `photo` of that person or step. Advice that is our own takes the source `own-advice`, so that readers can see it did not come from anywhere else: never pin it on a source that does not say it. Describe a tradition in terms its own members would accept, and use their own sources where you can. `guides.json` lists the guides in the order readers see them. Each guide has its own `"finished"` switch, which works like the country's.
  - **Behind the headline:** a guide of the kind `headline` gives the history behind news stories, and names them by key in `stories`. It shows at `/news/behind` and beside those stories, not among the other guides.
- `timelines/<name>.json`: news that goes on for years, at `/news/timelines/<name>`. Each event has a `date` to sort by ("2001-09"), the words readers see for it (`when`), a short text and one or more sources. `stories` names our own stories by key; each joins the timeline once it is published, so add the key of a new story here. `timelines.json` gives the order.
- `on-this-day.json`: for each language, what happened on each day of the year (`"day": "02-18"`), with a year and one or more sources. `page` is the exact page, where a source has one for each day. Leave out a date that good sources dispute, or write "By tradition".
- `church-calendar.json`: feasts, fasts and days of prayer. `rule` says when each falls, such as `12-25`, `easter-46` or `orthodox-easter+0`; `church_year.py` lists every form. A date that is simply announced each year must be added here each year.
- `family-tree.json`: the families of churches at `/family-tree`, each after the one it grew out of. `parent` and `year` say where its line leaves on the drawing, and `joins` names other families that came together in it, with the year. Leave `parent` out when a family has no single one. `guide` links to its guide.
- `articles/<name>.json`: an article at `/articles/<name>` on a person, a church or movement (`church`), an event, a place, a Bible translation (`bible`), a mission society (`society`), a `city`, a great church `building`, a `sunday` with one church or an original `document`, as its `kind` says. `countries` puts it on those countries' pages, `tradition` names a guide, `photo` borrows one of our photos, and `year` only sorts the lists: readers never see it. For each language it has a title, a summary, facts for the box at the top, and sections of short passages. Every fact and passage has one or more sources, and a section may have a `photo`. A passage with `quoted` is shown as a quotation: its `text` is someone's exact words, copied from the source and with no quotation marks around them, and `quoted` says who said them or where in a document they stand. Keep quotations from texts still in copyright to a few lines, and explain a document in our own words around them. Lead with a picture of the subject itself, not of somewhere that stands in for it.
  - **Mission societies** are shown together at `/mission-organizations`, also set in `frontend/src/lib/collections.ts`. `tradition` decides the group: `catholic`, `evangelical` for an independent mission, or any other for a mission of a church. A photo is welcome but not needed, because many missions have none we may use. For a mission in a country where Christians are at risk, name no place of work and no present worker.
  - **Cities, buildings and Sundays** also have pages that show them all with photos: `/cities`, `/great-churches` and `/sundays`, set in `frontend/src/lib/collections.ts`. Each needs a `photo`, and may have a `gallery` of further photos we hold. A page on a Sunday rests on the account of someone who was there, or on the church's own words. Its first fact says whose account it is and from when, and its photos show that same congregation.
  - **Links make themselves.** The first time a page mentions an article's title, or one of its `names`, those words link to it, and the article lists the page under "What links here". This covers other articles, guides, country timelines and histories. So a name must mean this subject and nothing else anywhere on the site: "Augustine of Hippo", never "Augustine". Case counts, and only whole words match. Two articles cannot share a name.
  - **News:** a story lists the articles that explain it: those its text names, and any others in `"articles": ["desmond-tutu"]` in its news file. After it is loaded, choose them in the admin.
  - Each article has its own `"finished"` switch, which works like the country's.
- `children/<slug>.json`: the country's page for children at `/countries/<slug>/children`, for each language: the capital, five or six short facts, a prayer and questions to talk about. Each fact has one source and one quiz question that the fact answers; `answer` counts from 0. Write for a child of about eight, keep violence out, and leave no wrong answer that could be right. These pages have their own `"finished"` switch, which works like the country's.
- `persecution.json`, `persecution/<name>.json` and `persecution-countries.json`: the hub at `/persecution`. They are read as they are, so there is nothing to load. The first gives the order of the subjects and holds what the hub's own pages show: the numbers, causes, week of prayer, history, Day of Prayer and organisations. Each subject has a file. A passage with no source is our own advice, never a fact. The third has the 50 countries on Open Doors' World Watch List, with the six parts of each score, its place on the list for five years and two short texts. Scores and order come from the world figures, so when a new list appears in January, update both. The hub's pages stay out of Google until `"finished"` is true.
- `photo-essays.json` and `photo-essays/<name>.json`: stories told in 10 to 15 pictures, at `/photo-essays/<name>`. The first gives the essays in order, each with a title, a summary, the photo it opens on and its own `"finished"` switch. Each file lists the pictures in order. A picture names a photo we hold, such as `ghana/kumasi-wesley`, and has a title and one short, sourced text. A deploy stops if we do not hold the photo.
- `worship.json` and `worship/<name>.json`: how Christians sing, feast and paint, at `/worship/<name>`. The first gives the pages in order, each with a title, a summary, a photo and its own `"finished"` switch, which works like the country's. Each file holds entries under a `group` heading, with a place, a time, the `countries` whose pages link to it, and short passages with one or more sources.
  - **Words of a song:** quote them only where they are out of copyright, or their licence allows it, and name the source. Otherwise tell the story and leave the words out.
  - **The Lord's Prayer:** `lords-prayer.json` has it in 100 languages, copied word for word from a Bible we may quote. `rights` gives the licence, and each was read on that Bible's own page. A Bible whose licence bars commercial use does not belong here.
- `learn/`: what people do together or day by day, at `/learn`. The code is its own Django app, `backend/learn`. All of it carries `noindex`.
  - `courses/<name>.json`: a `journey` (days of prayer), a `group` course (weeks), `lessons`, or a full `course` in parts. A part of a full course also has an `aim`, `dates` with sources, `places` for its map (latitude, longitude), `points` to remember and `words` from the glossary. Each step has a photo we hold, a verse and passages with sources. Scripture is the Open Word Bible, word for word. A course with a `quiz` makes one from the `quiz` questions in each lesson. Every course has a leader's kit at `/learn/<name>/kit`, with slides and handouts made from the same file.
  - `quizzes/<name>.json`: every question has a source and a reply that teaches something; `answer` counts from 0. A photo's caption shows only after an answer, so its `alt` text must not name the place.
  - `glossary.json`: church words, each with a `meaning`, a `group` and its `sources`. The first use of a word on a page links to it (`backend/atlas/links.py`), also by its other `forms`. An article's name always wins. Set `"linked": false` for a word with an everyday meaning too.
  - `paths/<name>.json`: a way through the site for one kind of reader, in stages. Each step names a page and says why to read it.
  - `family/<name>.json`: a sheet to print. What `content` holds depends on its `kind`; `frontend/src/routes/learn/family/[key]` draws each kind. In `match` and `timeline`, `order` mixes up the answers.
  - `reading-lists.json` and `books.json`: free books on Ochorus, by the slug in their address there. Add a book to `books.json` before you name it anywhere else.
- `photos/<slug>.json`: a country's photos in order, each with its credit and licence. The first one leads the page. A country can have photos before it has a page: the prayer pages use the first one, and news about the place can too. `photos/home.json` is the home page slideshow. `photos/archive.json` holds pictures that belong to no country page, mostly portraits, paintings and historic places, for articles, histories and guides to name. The files are `frontend/static/photos/<slug>/<file>-800.webp` and `-1600.webp`. To make them from full-size photos and a `photos.json` list, run `uv run scripts/import_photos.py <folder> <slug>`.
- `photo-albums.json`: the albums on the photos page at `/photos`, in order: each has a name for each language, a cover, and its photos as `kenya/file-name` or `home/file-name`. The page shows every photo we hold without being told, except the archive's, each once and mixed by country, so a new photo needs an album only to be found by subject. A home page photo's country comes from the start of its file name, so begin the name with the country's, as in `places.json`. The photo of the week is one of the home page's.
- `spread.json`: the animated map at `/spread`, in the order it is told. Each moment has a year (for sorting and for the period buttons), the date as readers see it (`when`), where it happened (`at`: latitude, longitude, or `null` for the whole world), one or more sources, and its text in each language. `"faded": true` marks a church that was lost or driven underground; it must use the same `at` as the earlier moment it ends. The page carries a `noindex` tag until a person has reviewed it.
- `news/<key>.json`: draft stories. Each is loaded once and then belongs to the editors. Its `photo` names one of our photos, as `"ghana/kumasi-wesley"`, and is the one thing a deploy still sets after publication. Every story needs one. Readers are told it is a library photo and not the event, so choose a place or a church, never people who could be taken for those in the story, and nobody recognisable where the story is about persecution. To publish, select it in the admin and choose "I have reviewed these: publish them".
- `places.json`: every country in the world, so news can be about a place that has no page yet.
  The home page map is `frontend/src/lib/map.json`, drawn by `scripts/build_map.py`. It shades each country as soon as it has a page. After adding a place, draw the map again.
- `regions.json`: the 19 parts of the world, in order, and the countries in each. They follow the United Nations' list (M49), except where most readers would look elsewhere: Egypt and Iran are in the Middle East, Cyprus in Southern Europe, the Caucasus with Central Asia, and Malawi, Mozambique, Zambia and Zimbabwe in Southern Africa. `view` is what the region's map shows: west, south, east and north. The page at `/regions/<slug>` makes itself from figures, the animated map, the prayer round and the country pages, so it needs no text.
- `topics.json`: the subjects at `/topics/<slug>`. A fact, history line or prayer in a country file, or a moment in `spread.json`, joins one with `"topics": ["bible"]`. A news draft can name topics too; after it is loaded, choose them in the admin. A topic nobody has listed stops the load.
  - Regions and topics each have their own `"finished"` switch, which works like the country's.
- `world/`: figures for every country a source covers, behind `/rankings` and `/needs`. One file for each measure, always from a single source, because figures from different sources don't compare. `regions.json` holds figures counted by continent. The three `pew-largest-…` files name each country's largest Christian tradition, with its share of the population in 2010; a country where two are level, or all are under 0.1%, is in none. Run `uv run scripts/update_world_bank.py` for the latest World Bank figures. Pew's come from the table named in `sources.json`: where Pew prints no count of Christians, ours is its population times its share, and growth compares 2010 with 2020 where Christians were at least a million people and 5% of the population in both years.
- `numbers/`: the figures behind the pages at `/data`: the world church as 100 people, then and now, Bible translation, religious freedom and missionaries. Each file holds its numbers and source keys once, and its words by language, in the same order. The API reads them as they are (`atlas/numbers.py`), so nothing is loaded into the database, and tests check that they add up.
  - **Each month:** `bible.json` holds Wycliffe UK's counts, which change monthly. Change the numbers, `date` and the source's title together, and the two counts in the message `data_bible_line`.
  - **Freedom:** answers are Pew's for one year, as places in the list of `answers` for each question. Pew's terms allow excerpts, so keep to a few questions and to countries with a page.
  - **1900 by country:** `then-and-now.json` has a 1910 count for the six countries Pew names. We have found no other figures we may use.
- `charts/`: yearly World Bank figures since 1960, ages, religions and each country's neighbours, for the charts on country pages and for `/chart-builder`. The API reads them as they are (`atlas/charts.py`). `scripts/update_charts.py` fetches the World Bank ones again. Pew's religions are typed in from its reports.
- `library.json`: the sentences that turn figures into facts for the fact library, `/facts/library`. Everything else in the library comes from the countries, articles and spread map (`atlas/library.py`), so a new fact there is in the library by itself.
- `feeds.json`: the news feeds we look through, each with its publisher and what its `terms` allow. Set `"page": true` for a news page with no RSS whose links carry their date. Leave out `publisher` for a feed that gathers from many sites.
  - Asked for and not used, because their terms or their sites do not allow it without permission: Vatican News, Orthodox Times, UCA News, ACI Africa, Anglican Communion News Service, UM News, Adventist News Network, Sight Magazine.
- `search.json`: for each language, the words search ignores and the words it treats as alike.

### Packs for churches

`/churches` gathers everything a church can use, with this Sunday's mission moment and every country's pack. `/countries/<slug>/pack` offers slides, a handout and a prayer sheet, all made from the country's own content, so they are never out of date and nothing extra needs writing. Slides are described once, as plain data, in `frontend/src/lib/slides/pack.ts`; the reader's browser draws them on the page and writes the PowerPoint file, so the server does no work. The two sheets are ordinary pages with print styles. Packs always carry `noindex`, because they repeat the country page.

### Infographics and explainers

`/infographics` lists both. They carry `noindex`: the first because they repeat the country page, the second until someone has reviewed them.

- **A country on one page**, at `/countries/<slug>/infographic`: one sheet of A4 to print or send, drawn in the reader's browser from the country's own figures, history and facts. `backend/content/infographics.json` chooses what there is room for: six dates by their label and three facts by their first words, both in English. Where counts of Christians differ, name the fact that says so as the `note`, and it stands right under the numbers. If you reword a line named there, change it there too; a test tells you. A country gets its page, and the link to it, by being in that file. The layout is in `frontend/src/lib/slides/infographic.ts`.
- **An explainer** is a drawing with numbers on it, and a few sourced sentences for each. The words are in `backend/content/explainers/<key>.json`, with its own `"finished"` switch. `drawing` describes the picture for people who can't see it. The drawing is a component in `frontend/src/lib/drawings/`, and `DRAWINGS` in `frontend/src/routes/infographics/[key]/+page.svelte` says where its numbers go. Draw a tradition's church as its own members would recognise it.

### Charts and downloads for others

`/charts` gives churches the code to put a chart on their own site. The charts are the pages under `/embed`, the only ones another site may show in a frame. Each carries its source and a link back; keep them there. `/embed/chart` shows a chart a reader made in `/chart-builder`. The numbers behind one can be downloaded only when they are the World Bank's. Offer only figures whose terms allow it: Wycliffe's do not say, so there is no chart of them.

`/downloads` holds CSV files, made when asked for. They contain only World Bank and Agenzia Fides figures, which are CC BY 4.0, and our own timelines. Pew and Open Doors figures must never go in one. Country timelines come only from finished pages, because a file someone has saved can't be corrected.

### Pictures of facts

Every fact has a "Make a picture" button, which opens `/countries/<slug>/share`. The reader picks a shape and one of the country's photos, and the browser draws the picture, so new facts and photos need nothing extra. It starts with the photo matched to the fact as its mission moment, or else the country's lead photo. The source, our name and the photo's credit are part of every picture; keep them there. The shapes are in `frontend/src/lib/slides/card.ts`.

### Pictures for shared links

When someone shares a page, messaging apps show the page's own photo. `/share/<folder>/<file>.jpg` draws it when asked for: the photo, our name, and the photo's credit, which a news story's calls a library photo. Give `PageHead` the page's `photo` and the rest follows. The credit is always there; when our fonts lack its letters (Cyrillic, Korean and others), or a page has no photo, the picture is `/share.png` instead. `MALLOC_ARENA_MAX=2` in the start command keeps the server's memory low while it draws.

### Tools for visitors

- **Ask (`/ask`).** Answers are our own lines, word for word, each with its sources. `backend/atlas/ask.py` picks them by matching words; no AI writes anything, and it costs nothing. When nothing matches well it says so. The words it leaves out or treats as alike are under `ask` in `search.json`. A question that a guide's title or heading asks too gets that guide's answer; `pages` there lists other wordings for one. "Is the church growing in …?" gets the figures for each year we have, and with any count of Christians come the country page's facts that say other counts differ.
- **Your church's world map (`/church-map`).** The church's name and countries live only in the page's address, so nothing is stored. The browser draws the picture.
- **Listen.** The button in the header reads a page aloud with the browser's own voice, so it is free. Some browsers make that voice on their maker's servers. Where no voice starts, the reader is told so. `frontend/src/lib/speech.ts` decides what is read: headings and text, not menus, tables or references. Put `data-silent` on anything else it should skip.
- **Report a mistake (`/report`).** Reports are kept in the admin, under Reports, with the page they are about and nothing about the reader. Set `REPORTS_TO` on the API service to have them emailed too, at most 10 a day. It needs `RESEND_API_KEY`. Never write the address in this repository.
- **Follow a country (`/follow`).** By email (below), or with a news reader app from `/news/feed.xml?c=kenya&c=ghana`.

### The news desk

1. **Find.** In the admin, open Leads and choose "Look for news now", or run `uv run python manage.py find_news`. It saves headlines and links from `feeds.json`, never article text. Mark each one "Chosen" or "Not for us"; the rest are deleted after 30 days.
2. **Draft.** Open and read every report you use. Write what happened (`summary`), why it matters (`background`) and how to pray (`prayer`) in our own words, with a link for every fact. A serious claim needs two independent reports; if there is only one, the story says who claims it. Put anything the reviewer should check in `reviewer_note`: readers never see it, but this repository is public, so nothing sensitive belongs there.
3. **Review.** A person publishes it in the admin. It then shows at `/news`, on the home page, in search, and on the page of each country it names. It also gets a page of its own to share, at `/news/<key>`. `/news?country=<slug>` and `/news?topic=<slug>` gather the stories about one country or subject.
   **The weekly round.** Aim for five to seven new drafts a week, each resting on two independent reports, with at least one in three good news. Not two copies of the same agency's report: those are one source. A person's own memory or a church's own event may rest on one. A second report whose headline or address names someone we protect is not linked. Then a person reviews them in one sitting, by Sunday if they are to be in Monday's email.
4. **Correct.** Change the story in the admin and say what was wrong in `correction`, which readers see. Any change to a published story takes it off the site, and its shared link stops working, until a person publishes it again.

These pages make themselves from published stories: `/news/week/sheet` (one side of paper for a church to print: up to five of the week's stories, two of them good news, and three prayers), `/news/week` (the newest week with at least four stories, up to eight of them in full, no more than two from one region), `/news/good` (stories with "Good news" ticked in the admin, or `"good_news": true` in a new file) and the timelines. All of them, `/on-this-day` and `/church-calendar` carry `noindex` until the owner opens them.

`/news/how-we-check` tells readers all this. Change it whenever the way we work changes, or when a new source fills a gap it names.

`/news`, each story's page and `/news/how-we-check` carry a `noindex` tag until the owner decides there is enough news for Google. So do `/rankings` and `/needs`, until the owner has seen them, and `/data` and the pages it leads to.

**What Google may list (the owner's choice, December 2026: in stages).** The home page, About, and the first 15 countries with their histories, and 10 guides and 20 articles (listed in `backend/atlas/tests.py`), with the lists that lead to them. The country list, Compare, Pray, Facts and Mission moment carry `noindex` by rule, whatever the countries' switches say. More pages come when the owner has reviewed them and says so. Tests in both halves of the code hold this list, so change them with it.

Give each country `"other_names"` in its file ("Kenyan", "DRC"), so search recognises them.

To add a language:

1. Add it to `frontend/project.inlang/settings.json`, and its own name to `LANGUAGE_NAMES` in `frontend/src/lib/languages.ts`. The menu of languages appears by itself.
2. Translate `frontend/messages/en.json`. When you add words to it later, add them to every language: a test checks this, because a missing one would be shown in English.
3. Add its text to the files in `backend/content/`, line for line in the same order as the English, with the same sources. A test checks this for the countries and histories. A country with no text in a language does not appear in that language.
4. List the sections it does not have yet under `NOT_YET` in `languages.ts`, so that no link leads to an empty page.

A new language is hidden from readers at first: the menu of languages leaves it out, and its addresses lead to the English pages. To show it, the owner sets `SHOW_UNCHECKED_LANGUAGES` to `true` on the website's service in Render. (Set it yourself to see these languages on your own machine.)

Once shown, a new language stays out of Google, and every page says that its translation has not been checked. To open it, a fluent reader who knows church vocabulary checks it, then the owner asks for two things: the language in `LISTED_LANGUAGES` in `frontend/src/lib/site.ts`, and `"finished": true` in that language's block of each country they checked.

French, Spanish and Portuguese each have 15 countries with their histories, the regions, the topics, the photo albums, and the menus and buttons. No one has checked them yet. The guides, courses, articles, children's pages, family tree, worship pages, photo essays, church in numbers, spread map, prayer calendar, news, On this day, the church’s year, questions and answers, and emails are only in English.

### Pray for the world

`backend/content/prayer-year.json` gives every country in the world a day in turn, on the Pray page, the home page and in the daily email. `order` is the round, which began on 1 January 2027 and starts again after the last country. `/pray/calendar` lists every country's day, and `/pray?day=2027-03-05` opens one.

Each prayer is read again months later, so it asks and gives thanks, and leaves out numbers, dates and news. Name no person or place at risk. `in_sentence` is for names that need "the": "Pray for the Netherlands". A country's own page keeps its week of seven prayers, from its country file.

## Photos on Cloudflare R2

Not switched on yet. The site serves its photos from `frontend/static/photos/`. R2 will hold them once there are too many for the repository. The plan is two buckets:

- `church-observer-photos`: the web sizes the site shows, readable by anyone at `https://photos.church.observer`.
- `church-observer-library`: the full photo library, private. Do not connect a public address to it: a photo shown without its credit breaks its licence.

`uv run scripts/upload_photos.py <folder> <bucket>` copies a folder, skips what is already there and never deletes. `--preview` sends nothing. It reads `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY` from the environment; keep them out of this repository.

To switch the site over:

1. Run `uv run scripts/upload_photos.py frontend/static/photos church-observer-photos`, and open one photo at its new address.
2. Set `PHOTOS` in `frontend/src/lib/site.ts` to `https://photos.church.observer`. The build then allows that address in the security policy. To go back, set it to `/photos`.
3. Once that has been live for a while, new photos can stay out of the repository. `test_every_photo_has_its_files` looks for them here, so change it then.

Any script in the browser that reads a photo's bytes, rather than showing it, also needs a CORS rule on the bucket for `https://church.observer`.

To take a photo down, remove it from the page, delete both sizes from the bucket, and purge their addresses in Cloudflare's cache. Browsers keep a copy for up to a day.

## Daily prayer by email

Readers sign up on the Pray page and confirm from a link we email them. [Resend](https://resend.com) keeps the list, sends the prayer and handles unsubscribing; our database holds no addresses. The sign-up form stays hidden until both of the first two settings are on the API service:

- `RESEND_API_KEY`: a key with full access. Sending access alone can't add readers to the list.
- `RESEND_SEGMENT_ID`: the list, called a segment at Resend.
- `EMAIL_FROM`: optional. The default is `Church Observer <prayer@church.observer>`, and its domain must be verified at Resend.
- `EMAIL_POSTAL_ADDRESS`: optional, shown at the foot of each prayer. Many countries require one in emails to a list.

`python manage.py send_prayer` sends today's prayer, by the UTC calendar, and only once however often it runs. Run it daily from a Render cron job. `--preview` prints the email and sends nothing; `--to you@example.org` sends it to one address as a test.

Keep the API at one process: the limits on sign-up emails are counted in its memory. When Resend is on a paid plan, raise `CONFIRMATIONS_A_DAY` in `backend/atlas/emails.py`.

## News by email

Readers choose countries at `/follow` and confirm from a link. They get at most one email a week for each country, and none in a week with no news. It holds only the stories a person approved in the last week, Monday to Sunday. Email following stays hidden until `RESEND_API_KEY` and `RESEND_NEWS_SEGMENT_ID` are both on the API service. That is a second segment, apart from the daily prayer's. Each country becomes a topic at Resend when its first reader follows it, so readers can leave one country and keep the rest.

Readers can also ask for "The church this week" on the news pages. It is one email about the whole world: up to eight of the stories approved in the last week, chosen as `/news/week` chooses them, ending with the good news and three prayers. It uses the same segment and is one more topic there, so it needs no setting of its own.

`python manage.py send_country_news` sends last week's news, both kinds. Run it every Monday from a Render cron job. Running it twice sends nothing twice. `--preview` prints the emails and sends nothing.

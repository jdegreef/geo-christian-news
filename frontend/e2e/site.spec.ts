import { readdirSync, readFileSync } from 'node:fs';
import { stat } from 'node:fs/promises';
import { expect, test } from '@playwright/test';

test('a reader goes from the home page to a country and compares it', async ({ page }) => {
	await page.goto('/');
	// The home page shows a few countries, and leads to the rest.
	const countries = page
		.locator('main section')
		.filter({ has: page.locator('h2:text-is("Countries")') });
	await expect(countries.locator('li h3')).toHaveCount(6);
	await page.getByRole('link', { name: /^See all \d+ countries$/ }).click();
	await page.getByRole('main').getByRole('listitem').getByRole('link', { name: 'Nigeria' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Nigeria');
	await expect(page.locator('[aria-current=date]')).toHaveCount(1);
	await page.getByRole('button', { name: 'Pressure on Christians' }).click();
	await expect(page.getByText('No score', { exact: true })).toHaveCount(47);
});

test('draft news stays off the page', async ({ page }) => {
	await page.goto('/countries/nigeria');
	await expect(page.getByRole('heading', { name: 'In the news' })).toHaveCount(0);
	await page.goto('/news');
	await expect(page.getByText('waiting for a person to check them')).toBeVisible();
	await expect(page.locator('main li')).toHaveCount(0);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	expect((await page.goto('/news/plateau-arrests'))?.status()).toBe(404);
});

test('a reader finds what happened on a day, and what the church keeps next', async ({ page }) => {
	await page.goto('/on-this-day?day=2026-02-18');
	const days = page.getByRole('main');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('February 18');
	await expect(days.getByText('dies in Eisleben')).toBeVisible();
	await page.getByRole('link', { name: 'The day after' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('February 19');
	await page.getByRole('link', { name: 'October', exact: true }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('October in church history');
	expect((await page.goto('/on-this-day/13'))?.status()).toBe(404);

	await page.goto('/church-calendar');
	await expect(page.getByRole('heading', { name: 'Easter', exact: true })).toHaveCount(1);
	await expect(page.getByRole('heading', { name: 'Orthodox Easter' })).toHaveCount(1);
});

test('the pages that grow out of the news stay out of search engines', async ({ page }) => {
	const news = ['week', 'behind', 'good', 'timelines', 'timelines/ukraine-war'];
	const paths = [...news.map((name) => `/news/${name}`), '/on-this-day', '/on-this-day/3'];
	for (const path of [...paths, '/church-calendar', '/guides/why-plateau-is-attacked']) {
		await page.goto(path);
		await expect(page.locator('meta[name=robots]'), path).toHaveAttribute('content', 'noindex');
	}
	// With every story still a draft, no page may show one.
	await page.goto('/news/timelines/plateau-violence');
	await expect(page.getByText('Our report')).toHaveCount(0);
	// A week with no stories offers no sheet to print.
	await page.goto('/news/week');
	await expect(page.getByRole('link', { name: 'Print the Sunday sheet' })).toHaveCount(0);
	expect((await page.goto('/news/week/2026-12-21/sheet'))?.status()).toBe(404);
});

test('a reader finds out how stories are chosen, checked and corrected', async ({ page }) => {
	const name = 'How we choose, check and correct stories';
	for (const from of ['/about', '/news']) {
		await page.goto(from);
		await page.getByRole('main').getByRole('link', { name }).click();
		await expect(page.getByRole('heading', { level: 1 })).toHaveText(name);
	}
	await expect(page.getByText('drafted by Claude')).toBeVisible();
	await expect(page.getByRole('link', { name: 'Agenzia Fides' })).toBeVisible();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
});

test('a reader goes from the worship pages to a prayer and a country', async ({ page }) => {
	await page.goto('/worship');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(page.locator('main li h2')).toHaveCount(5);
	await page
		.getByRole('link', { name: /Lord’s Prayer/ })
		.first()
		.click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText(/100 languages/);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.goto('/worship/songs');
	await page.locator('#fiji-harmony').getByRole('link', { name: 'Fiji', exact: true }).click();
	await expect(page.getByRole('heading', { name: 'How Fiji worships' })).toBeVisible();
	expect((await page.goto('/worship/atlantis'))?.status()).toBe(404);
});

test('a photo essay tells its story in order and opens a picture on the whole screen', async ({
	page
}) => {
	await page.goto('/photos');
	await page.getByRole('link', { name: 'Churches cut from the rock' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Churches cut from the rock');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(page.locator('ol > li h2')).toHaveCount(14);
	await page.waitForLoadState('networkidle');
	await page.locator('#picture-14 a.photo').click();
	const viewer = page.getByRole('dialog', { name: 'Photo viewer' });
	await expect(viewer).toContainText('14 of 14');
	await page.keyboard.press('ArrowRight');
	await expect(viewer).toContainText('1 of 14');
	await page.keyboard.press('Escape');
	await expect(viewer).toBeHidden();
	expect((await page.goto('/photo-essays/atlantis'))?.status()).toBe(404);
});

test('search engines may list the finished pages', async ({ request }) => {
	const site = 'https://church.observer';
	const sitemap = await (await request.get('/sitemap.xml')).text();
	const listed = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map((found) => found[1]);
	// The home page, About, two pages for each of the first 15 countries, 10 guides and
	// 20 articles, and the three lists that lead to them.
	expect(listed).toHaveLength(65);
	const open = ['', 'about', 'guides', 'guides/orthodox', 'articles', 'great-churches'];
	expect(listed).toEqual(expect.arrayContaining(open.map((path) => `${site}/${path}`)));
	for (const address of listed) {
		const html = await (await request.get(new URL(address).pathname)).text();
		expect(html, address).not.toContain('name="robots"');
		expect(html, address).toContain(`rel="canonical" href="${address}"`);
	}
});

// Apart from the test above, because the two together can outlast one test's 30 seconds.
test('search engines may list nothing but the finished pages', async ({ page, request }) => {
	const hidden = [
		'uganda',
		'uganda/history',
		'kenya/children',
		'kenya/pack',
		'kenya/share',
		'kenya/infographic'
	];
	const lists = [
		'countries',
		'compare',
		'pray',
		'facts',
		'mission-moment',
		'children',
		'news',
		'churches'
	];
	const tools = ['ask', 'follow', 'church-map?c=kenya', 'report'];
	const read = [
		'guides/lutheran',
		'guides/the-church-in-china',
		'articles/frumentius',
		'mission-organizations',
		'cities',
		'topics'
	];
	const learn = ['learn', 'learn/thirty-days', 'learn/thirty-days/1', 'learn/one-church/print'];
	const kit = ['glossary', 'learn/paths/families', 'learn/one-church/kit'];
	const play = ['learn/reading', 'learn/quizzes/who-am-i', 'learn/family/word-search'];
	const stories = ['family-tree', 'photo-essays'];
	const more = [...lists, ...tools, ...read, ...learn, ...kit, ...play, ...stories];
	for (const path of [...hidden.map((name) => `countries/${name}`), ...more]) {
		await page.goto(`/${path}`);
		await expect(page.locator('meta[name=robots]'), path).toHaveAttribute('content', 'noindex');
	}
	// The site also answers at its Render address, which must never be listed.
	expect((await request.get('/countries/kenya')).headers()['x-robots-tag']).toBe('noindex');
});

test('a reader opens the full history and checks a source', async ({ page }) => {
	await page.goto('/countries/kenya');
	await page.getByRole('link', { name: 'Read the full history' }).click();
	await expect(page).toHaveTitle(/Christian history of Kenya/);
	await page.locator('#chapter-0 sup a').first().click();
	await expect(page).toHaveURL(/#ref-1$/);
	await expect(page.locator('#ref-1 a')).toHaveAttribute('href', /^https:/);
	expect((await page.goto('/countries/atlantis/history'))?.status()).toBe(404);
});

test('a newcomer reads the first guide, checks a source and goes on to a tradition', async ({
	page
}) => {
	await page.goto('/');
	await page.getByRole('link', { name: 'Read the guide' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText(/New here/);
	await expect(page.locator('meta[name=robots]')).toHaveCount(0);
	await page.locator('#part-0 sup a').first().click();
	await expect(page).toHaveURL(/#ref-1$/);
	await expect(page.locator('#ref-1 a')).toHaveAttribute('href', /^https:/);
	await page.getByRole('main').getByRole('link', { name: 'The Orthodox Church' }).click();
	await expect(page).toHaveURL(/\/guides\/orthodox$/);
	await page.getByRole('main').getByRole('link', { name: 'All guides' }).click();
	await expect(page.getByRole('heading', { name: 'Big questions' })).toBeVisible();
	expect((await page.goto('/guides/atlantis'))?.status()).toBe(404);
});

test('a reader follows links from a history to an article, and on to others', async ({ page }) => {
	await page.goto('/countries/ethiopia/history');
	await page.getByRole('article').getByRole('link', { name: 'Frumentius' }).first().click();
	await expect(page).toHaveURL(/\/articles\/frumentius$/);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const links = page.locator('#links');
	await expect(links.getByRole('link', { name: 'Ethiopia' }).first()).toBeVisible();
	await page.locator('#part-0, #part-1, #part-2').getByRole('link', { name: 'Athanasius' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Athanasius of Alexandria');
	await page.locator('#facts').getByRole('link', { name: 'Egypt', exact: true }).click();
	await page.locator('#articles').getByRole('link', { name: 'Athanasius of Alexandria' }).click();
	await page.getByRole('main').getByRole('link', { name: 'All articles' }).click();
	await expect(page.getByRole('heading', { name: 'Churches and movements' })).toBeVisible();
	await page.getByRole('link', { name: 'Mission societies' }).click();
	await expect(
		page.locator('#society').getByRole('link', { name: 'The Franciscans' })
	).toBeInViewport();
	expect((await page.goto('/articles/atlantis'))?.status()).toBe(404);
});

test('a reader prays through a day of the journey, and the site remembers where they are', async ({
	page
}) => {
	await page.goto('/pray');
	await page.getByRole('link', { name: 'Pray for the world in 30 days' }).click();
	await page.getByRole('link', { name: 'Begin', exact: true }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText(/^Egypt/);
	await page.getByRole('button', { name: 'Mark as done' }).click();
	await expect(page.getByRole('button', { name: 'Done' })).toBeVisible();
	await page.getByRole('link', { name: /^Next: Ethiopia/ }).click();
	await expect(page.getByRole('button', { name: 'Mark as done' })).toBeVisible();
	await page.goto('/learn/thirty-days');
	await expect(page.getByText('1 of 30 done.')).toBeVisible();
	await page.getByRole('link', { name: /^Go on: Ethiopia/ }).click();
	await expect(page).toHaveURL(/\/learn\/thirty-days\/2$/);
	expect((await page.goto('/learn/thirty-days/31'))?.status()).toBe(404);
	expect((await page.goto('/learn/atlantis'))?.status()).toBe(404);
});

test('every step of every path leads to a page', async ({ page, request }) => {
	await page.goto('/learn');
	const paths = page.locator('#paths a.card');
	await expect(paths).toHaveCount(5);
	const addresses = await paths.evaluateAll((links) =>
		links.map((link) => (link as HTMLAnchorElement).pathname)
	);
	const steps = new Set<string>();
	for (const address of addresses) {
		await page.goto(address);
		const cards = page.locator('.stages a.card');
		for (const card of await cards.all()) steps.add((await card.getAttribute('href'))!);
	}
	expect(steps.size).toBeGreaterThan(25);
	for (const step of steps) expect((await request.get(step)).status(), step).toBe(200);
	expect((await page.goto('/learn/paths/atlantis'))?.status()).toBe(404);
});

test('a reader meets a church word in a course and looks it up', async ({ page }) => {
	await page.goto('/learn/story-of-the-church/2');
	await expect(page.getByRole('img', { name: /^A map of the places/ })).toBeVisible();
	await page
		.getByRole('article')
		.getByRole('link', { name: 'bishop', exact: true })
		.first()
		.click();
	await expect(page).toHaveURL(/\/glossary#bishop$/);
	await expect(page.locator('#bishop')).toBeInViewport();
	await page.getByLabel('Find a word').fill('icon');
	await expect(page.locator('dt').first()).toHaveText('icon');
	await page.getByRole('button', { name: 'The Bible' }).click();
	await expect(page.getByText('No word here matches that.')).toBeVisible();
});

test('a leader looks at the slides, downloads them and opens the handout', async ({ page }) => {
	await page.goto('/learn/story-of-the-church');
	await page.getByRole('link', { name: 'Leader’s kit' }).click();
	const part = page.locator('#part-3');
	await part.getByText('Look at the slides').click();
	await expect(part.getByRole('img').first()).toBeVisible();
	const download = page.waitForEvent('download');
	await part.getByRole('button', { name: 'Download the slides' }).click();
	expect((await download).suggestedFilename()).toBe('story-of-the-church-3.pptx');
	await part.getByRole('link', { name: 'Open the handout' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Who is Jesus?');
	await expect(page.getByRole('heading', { name: 'Talk about it' })).toBeVisible();
});

test('a photo quiz names the place only after an answer, and gives its source', async ({
	page
}) => {
	await page.goto('/learn/quizzes/which-country');
	const first = page.getByRole('main').getByRole('listitem').first();
	await expect(first.getByText('Lalibela')).toHaveCount(0);
	await first.getByRole('button', { name: 'Peru' }).click();
	await expect(first.getByText('The answer is: Ethiopia.')).toBeVisible();
	await expect(first.getByRole('link', { name: /UNESCO/ })).toBeVisible();
});

test('every word on the word search can be found in its square', async ({ page }) => {
	await page.goto('/learn/family/word-search');
	const letters = await page
		.getByRole('img', { name: /^A square/ })
		.first()
		.locator('span')
		.allTextContents();
	const size = Math.sqrt(letters.length);
	const at = (x: number, y: number) => (x < size && y < size ? letters[y * size + x] : ' ');
	const lines = letters.flatMap((_, i) =>
		[
			[1, 0],
			[0, 1],
			[1, 1]
		].map(([dx, dy]) =>
			Array.from({ length: size }, (_, n) =>
				at((i % size) + n * dx, Math.floor(i / size) + n * dy)
			).join('')
		)
	);
	const words = await page.locator('ul.words b').allTextContents();
	expect(words).toHaveLength(16);
	for (const word of words)
		expect(
			lines.some((line) => line.startsWith(word)),
			word
		).toBe(true);
});

test('search answers a big question with its guide', async ({ page }) => {
	await page.goto('/search?q=is+christianity+growing');
	await page.getByRole('link', { name: /^Is Christianity growing/ }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Is Christianity growing?');
});

test('a country page shows its words and figures, and an unknown one is a 404', async ({
	page
}) => {
	await page.goto('/countries/ghana');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Ghana');
	await expect(page.getByText('Seven in ten people in Ghana are Christian')).toBeVisible();
	await expect(page.getByRole('heading', { name: 'Life in Ghana' })).toBeVisible();
	await expect(page.getByText('of adults can read and write, 2021')).toBeVisible();
	expect((await page.goto('/countries/atlantis'))?.status()).toBe(404);
	await page.getByRole('main').getByRole('link', { name: 'All countries' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Countries');
});

test('the menu reaches every section, and opens and closes on a phone', async ({ page }) => {
	await page.goto('/');
	const menu = page.getByRole('navigation', { name: 'Main menu' });
	for (const name of ['Countries', 'News', 'Topics', 'Numbers', 'Pray', 'Learn', 'Photos']) {
		await menu.getByRole('link', { name }).click();
		await expect(menu.getByRole('link', { name })).toHaveAttribute('aria-current', 'page');
		await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
	}
	await page.setViewportSize({ width: 390, height: 800 });
	const button = menu.getByRole('button', { name: 'Menu' });
	await expect(menu.getByRole('link', { name: 'Pray' })).toBeHidden();
	await button.click();
	await expect(menu.getByRole('link', { name: 'Pray' })).toBeVisible();
	await page.keyboard.press('Escape');
	await expect(button).toBeFocused();
	await button.click();
	await menu.getByRole('link', { name: 'Numbers' }).click();
	await expect(page).toHaveURL(/\/data$/);
	await expect(button).toHaveAttribute('aria-expanded', 'false');
});

test('the footer lists the rest of the site, and the menu shows which section a page is in', async ({
	page
}) => {
	await page.goto('/');
	const footer = page.getByRole('contentinfo');
	const menu = page.getByRole('navigation', { name: 'Main menu' });
	for (const [link, section] of [
		['Facts for Sunday', 'Numbers'],
		['On this day', 'News'],
		['The family tree of the churches', 'Learn'],
		['Infographics and drawings', 'Learn']
	]) {
		await footer.getByRole('link', { name: link }).click();
		await expect(menu.locator('[aria-current=page]')).toHaveText(section);
	}
	await expect(footer.getByRole('link', { name: 'How we work' })).toBeVisible();
	await expect(footer.getByRole('link', { name: 'Report a mistake' })).toBeVisible();
});

test('the home page leads to a question, the week, the day and the 30 days of prayer', async ({
	page
}) => {
	const main = page.getByRole('main');
	await page.goto('/');
	await main.getByLabel('Your question').fill('How many Christians are in Kenya?');
	await main.getByRole('button', { name: 'Ask', exact: true }).click();
	await expect(page).toHaveURL(/\/ask\?q=How/);
	await page.goto('/');
	await main.getByRole('link', { name: 'Pray for 30 days, one country a day' }).click();
	await expect(page).toHaveURL('/learn/thirty-days');
	await page.goto('/');
	await expect(main.getByRole('heading', { name: 'On this day' })).toBeVisible();
	const worship = main.locator('section').filter({ hasText: 'Worship around the world' });
	await expect(worship.locator('li')).toHaveCount(4);
	await worship.getByRole('link', { name: /Lord.s Prayer in 100 languages/ }).click();
	await expect(page).toHaveURL('/worship/lords-prayer');
	await page.goto('/');
	await main.getByRole('link', { name: /The world church as 100 people/ }).click();
	await expect(page).toHaveURL('/hundred');
	await page.goto('/');
	const cards = (heading: string) =>
		main
			.locator('section')
			.filter({ has: page.getByRole('heading', { name: heading }) })
			.locator('li');
	await expect(cards('The learning centre')).toHaveCount(4);
	await cards('Stories in pictures').first().getByRole('link').first().click();
	await expect(page).toHaveURL(/\/photo-essays\/.+/);
});

test('the home page photos move by themselves, and stop when the reader takes over', async ({
	page
}) => {
	await page.goto('/');
	const photos = page.getByRole('group', { name: 'Photos' });
	await expect(photos).toContainText(/^\s*2 of/, { timeout: 10_000 });
	await photos.getByRole('button', { name: 'Next photo' }).click();
	await expect(photos.getByRole('button', { name: 'Play the photos' })).toBeVisible();
	await expect(page.locator('main img[aria-hidden=false]')).toHaveCount(1);
	await expect(page.locator('main img[aria-hidden=false]')).toHaveAttribute('alt', /.+/);
});

test('the home page photos stay still for a reader who asks for less motion', async ({ page }) => {
	await page.emulateMedia({ reducedMotion: 'reduce' });
	await page.goto('/');
	await expect(page.getByRole('button', { name: 'Play the photos' })).toBeVisible();
	await expect(page.locator('main section:first-of-type img')).toHaveCount(1);
});

test('the facts page opens with a few facts, and shows one topic a step at a time', async ({
	page
}) => {
	await page.setViewportSize({ width: 390, height: 844 });
	await page.goto('/facts');
	const facts = page.locator('main li.card');
	await expect(page.locator('main h2')).toHaveText('Today’s facts');
	await expect(facts).toHaveCount(6);
	const countries = await facts.locator('.eyebrow').allTextContents();
	expect(new Set(countries).size).toBe(6);

	await page.getByText('Choose a topic').click();
	await page.getByRole('link', { name: 'Where the church is growing' }).click();
	await expect(page).toHaveURL(/topic=growth/);
	const heading = page.getByRole('heading', { level: 2, name: 'Where the church is growing' });
	await expect(heading).toBeFocused();
	await expect(heading).toBeInViewport();
	await expect(facts.filter({ visible: true })).toHaveCount(12);
	await page.getByRole('button', { name: 'Show 12 more' }).click();
	await expect(facts.filter({ visible: true })).toHaveCount(24);
	await expect(facts.nth(12)).toBeFocused();

	await page.goto('/facts?country=atlantis');
	await expect(page.locator('main h2')).toHaveText('Today’s facts');
});

test('a pastor filters the facts to one country and copies one with its source', async ({
	page,
	context
}) => {
	await context.grantPermissions(['clipboard-read', 'clipboard-write']);
	await page.goto('/facts');
	await page.getByText('Choose a country').click();
	await page
		.getByRole('navigation', { name: 'Choose a country' })
		.getByRole('link', { name: 'Kenya' })
		.click();
	await expect(page).toHaveURL(/country=kenya/);
	await expect(page.locator('main h2')).toHaveText('Kenya');
	await expect(page.getByRole('link', { name: 'Ghana', exact: true })).toBeHidden();
	const copy = page.getByRole('button', { name: 'Copy with source' });
	await copy.first().click();
	await expect(page.getByRole('button', { name: 'Copied' })).toHaveCount(1);
	const copied = await page.evaluate(() => navigator.clipboard.readText());
	expect(copied).toMatch(/Kenya.*\nSource: .*https:\/\//s);
});

test('the prayer of the day follows the reader’s own calendar, and moves on tomorrow', async ({
	page
}) => {
	const title = page.locator('h1 + h2');
	await page.goto('/pray');
	const before = await title.textContent();
	const next = await page.locator('ol.next .about').first().textContent();
	expect(next).not.toBe(before);
	const tomorrow = new Date(Date.now() + 24 * 60 * 60 * 1000);
	const weekday = tomorrow.toLocaleDateString('en', { weekday: 'long' });
	await page.clock.setFixedTime(tomorrow);
	await page.goto('/pray');
	await expect(page.getByText(`${weekday}, today`).first()).toBeVisible();
	await expect(title).toHaveText(next!);
});

test('each day’s prayer has its background, figures and points to pray for', async ({ page }) => {
	// Cameroon is the last in the round.
	await page.goto('/pray?day=2027-07-18');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Pray for Cameroon');
	await page.getByRole('link', { name: 'Why we pray' }).click();
	await expect(page.getByRole('heading', { name: 'Background' })).toBeInViewport();
	expect(await page.locator('.points li').count()).toBeGreaterThan(2);
	await expect(page.locator('#behind dt')).toHaveCount(4);
	// Every line leads to its source.
	const cited = await page
		.locator('#behind sup a')
		.evaluateAll((all) =>
			all.map((a) => document.querySelector(a.getAttribute('href')!)?.querySelector('a')?.href)
		);
	expect(cited.length).toBeGreaterThan(4);
	for (const url of cited) expect(url).toMatch(/^https:/);
});

test('a reader finds a country in the prayer calendar and opens its day', async ({ page }) => {
	await page.goto('/pray');
	await page.getByText('More prayers').click();
	await page.getByRole('link', { name: 'See every country’s day' }).click();
	await expect(page.locator('main li')).toHaveCount(199);
	// Unfinished lists and single days stay out of Google.
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.getByRole('link', { name: 'Bahamas' }).click();
	await expect(page).toHaveURL(/\/pray\?day=20\d\d-\d\d-\d\d$/);
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Pray for the Bahamas');
	await expect(page.getByRole('link', { name: 'About the Bahamas' })).toHaveCount(0);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	// Kiribati is the hardest to place: tiny islands on both edges of the map.
	await page.goto('/pray/calendar');
	await page.getByRole('link', { name: 'Kiribati' }).click();
	await expect(page.locator('main svg .dot')).toBeInViewport();
	// A day already past, so that it is never today.
	await page.goto('/pray?day=2026-01-01');
	await expect(page.getByText('Thursday, January 1')).toBeVisible();
	await page.goto('/pray?day=2027-02-31');
	await expect(page.getByText(', today').first()).toBeVisible();
});

test('a reader goes from a list of great churches to one of them and back', async ({ page }) => {
	for (const path of ['/cities', '/sundays', '/mission-organizations']) {
		await page.goto(path);
		await expect(page.locator('meta[name=robots]'), path).toHaveAttribute('content', 'noindex');
	}
	await page.goto('/great-churches');
	await page.getByRole('link', { name: 'The cave church of Saint Simon' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText(
		'The cave church of Saint Simon'
	);
	await expect(page.getByRole('region', { name: 'Photos' }).getByRole('img')).toHaveCount(1);
	await page.getByRole('link', { name: 'All church buildings' }).click();
	await expect(page).toHaveURL(/\/great-churches$/);
	expect((await page.goto('/fr/cities'))?.status()).toBe(200);
});

test('a comparison keeps the chosen countries in its address', async ({ page }) => {
	await page.goto('/compare?c=ghana,kenya');
	const columns = page.locator('thead th');
	await expect(columns).toHaveText(['Measure', 'Ghana', 'Kenya']);
	await page.getByText('Choose countries').click();
	await page.getByLabel('Find a country').fill('niger');
	await page
		.getByRole('navigation', { name: 'Choose countries' })
		.getByRole('link', { name: 'Nigeria' })
		.click();
	await expect(page).toHaveURL(/c=ghana,kenya,nigeria/);
	await expect(columns).toHaveText(['Measure', 'Ghana', 'Kenya', 'Nigeria']);
	await page.goto('/compare?c=atlantis');
	await expect(columns).toHaveCount(6);
});

test('the email sign-up is hidden until the email service is set up', async ({ page }) => {
	await page.goto('/pray');
	await expect(page.getByRole('heading', { name: 'The next six days' })).toBeHidden();
	await page.getByText('More prayers').click();
	await expect(page.getByRole('heading', { name: 'The next six days' })).toBeVisible();
	await expect(page.getByLabel('Your email address')).toHaveCount(0);
	await page.goto('/pray/confirm?token=nonsense');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.getByRole('button', { name: 'Yes, send me the daily prayer' }).click();
	await expect(page.getByRole('alert')).toBeVisible();
});

test('a pastor finds a country’s pack from the page for churches', async ({ page }) => {
	await page.goto('/churches');
	await expect(page.getByRole('img', { name: /^Pray for/ })).toBeVisible();
	const packs = page.getByRole('navigation', { name: 'A pack for any country' });
	await page.getByLabel('Find a country').fill('KEN');
	await expect(packs.getByRole('link')).toHaveText(['Kenya']);
	await page.getByLabel('Find a country').fill('atlantis');
	await expect(page.getByText('No country has that name.')).toBeVisible();
	await page.getByLabel('Find a country').fill('kenya');
	await packs.getByRole('link', { name: 'Kenya' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Kenya: a pack for your church');
});

test('a country page opens with its key facts, then its story', async ({ page }) => {
	await page.setViewportSize({ width: 390, height: 844 });
	await page.goto('/countries/nigeria');
	const glance = page.getByRole('heading', { name: 'At a glance' });
	await expect(glance).toBeInViewport();
	await expect(page.locator('.glance dd a.source')).toHaveCount(4);
	const top = async (id: string) => (await page.locator(id).boundingBox())!.y;
	expect(await top('#history')).toBeLessThan(await top('#numbers'));
	// The chart of religions already draws 2010 and 2070.
	await expect(page.locator('#numbers .tiles').first()).not.toContainText('2070');
});

test('a pastor downloads the slides about a country and opens its two sheets', async ({ page }) => {
	await page.goto('/countries/kenya');
	await page.getByRole('link', { name: 'Get the country pack' }).click();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(
		page.getByRole('img', { name: /If Kenya were 100 people: 86 Christian/ })
	).toBeVisible();
	const download = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download PowerPoint' }).click();
	const file = await download;
	expect(file.suggestedFilename()).toBe('kenya-country-pack.pptx');
	expect((await stat(await file.path())).size).toBeGreaterThan(100_000);

	await page.getByRole('link', { name: 'Open to print: Handout' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('The church in Kenya');
	// Every number, fact and date leads to a source in the list.
	const last = await page.locator('.sources li').count();
	const refs = (await page.locator('article sup').allTextContents()).map(Number);
	expect(refs.length).toBeGreaterThan(10);
	expect(refs.every((n) => n >= 1 && n <= last)).toBe(true);

	await page.goBack();
	await page.getByRole('link', { name: 'Open to print: Prayer sheet' }).click();
	await expect(page.locator('article ol li')).toHaveCount(7);
	await page.emulateMedia({ media: 'print' });
	await expect(page.getByRole('navigation', { name: 'Main menu' })).toBeHidden();
	await expect(page.getByRole('button', { name: 'Print or save as PDF' })).toBeHidden();
});

test('the mission moment changes every Sunday, and a pastor can plan ahead', async ({ page }) => {
	await page.clock.setFixedTime(new Date('2027-03-03T12:00:00Z'));
	await page.goto('/mission-moment');
	await expect(page.getByText('For Sunday, Mar 7, 2027')).toBeVisible();
	const words = page.getByText('This week we are praying for');
	const now = await words.textContent();
	const coming = page.locator('main ol a');
	const next = await coming.nth(1).locator('b').textContent();
	await coming.nth(1).click();
	await expect(page).toHaveURL(/sunday=2027-03-14$/);
	await expect(page.getByText('For Sunday, Mar 14, 2027')).toBeVisible();
	await expect(words).toContainText(`praying for ${next}.`);
	expect(await words.textContent()).not.toBe(now);
	const download = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download as a picture' }).click();
	expect((await download).suggestedFilename()).toBe('mission-moment-2027-03-14.jpg');
	await page.goto('/mission-moment?sunday=nonsense');
	await expect(page.getByText('For Sunday, Mar 7, 2027')).toBeVisible();
});

test('a reader opens a country from the map on the home page', async ({ page }) => {
	await page.goto('/countries');
	const count = await page.locator('main li h2').count();
	await page.goto('/');
	const map = page.getByRole('navigation', { name: 'World map' });
	// Every country with a page is on the map.
	await expect(map.getByRole('link')).toHaveCount(count);
	await expect(map.locator('text')).toHaveCount(0);
	await page.getByRole('link', { name: 'Africa', exact: true }).click();
	await expect(page).toHaveURL(/\?map=africa$/);
	await expect(map.locator('text', { hasText: 'Kenya' })).toBeVisible();
	await map.getByRole('link', { name: 'Kenya' }).click();
	await expect(page).toHaveURL(/\/countries\/kenya$/);
});

test.describe('on a phone', () => {
	test.use({ viewport: { width: 390, height: 800 }, hasTouch: true });

	test('a tap just beside a small country on the map still opens it', async ({ page }) => {
		await page.goto('/');
		const ghana = page.getByRole('navigation', { name: 'World map' }).getByRole('link', {
			name: 'Ghana'
		});
		await ghana.scrollIntoViewIfNeeded();
		const box = (await ghana.boundingBox())!;
		expect(box.width).toBeLessThan(12);
		await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height + 6);
		await expect(page).toHaveURL(/\/countries\/ghana$/);
	});
});

test('a reader changes the ranking and opens a country from it', async ({ page }) => {
	await page.goto('/compare');
	await page.getByRole('main').getByRole('link', { name: 'Country rankings' }).click();
	const rows = page.locator('main ol li');
	await expect(rows.first()).toContainText('United States');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.getByRole('link', { name: 'Most pressured' }).click();
	await expect(page).toHaveURL(/by=pressure/);
	await expect(rows).toHaveCount(50);
	await expect(rows.first()).toContainText('North Korea');
	await rows.getByRole('link', { name: 'Nigeria' }).click();
	await expect(page).toHaveURL(/\/countries\/nigeria$/);
	await page.goto('/rankings?by=nonsense');
	await expect(rows.first()).toContainText('United States');
});

test('the needs map shows each need, and says where a figure is missing', async ({ page }) => {
	await page.goto('/needs');
	await expect(page.getByRole('img', { name: /World map/ })).toBeVisible();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const allThree = page.getByRole('region', { name: 'Countries with all three needs' });
	await expect(allThree.getByRole('row').filter({ hasText: 'Nigeria' })).toHaveCount(1);
	// Nobody has measured poverty in Afghanistan, so its other two needs are a minimum.
	await expect(allThree.getByRole('row').filter({ hasText: 'Afghanistan' })).toHaveCount(0);
	const readout = page.locator('.readout');
	await page.locator('g[data-slug=afghanistan] path').first().hover();
	await expect(readout).toHaveText('Afghanistan at least two needs');
	await page.getByRole('link', { name: 'Poverty', exact: true }).click();
	await expect(page).toHaveURL(/show=poverty/);
	await page.locator('g[data-slug=afghanistan] path').first().hover();
	await expect(readout).toHaveText('Afghanistan Not enough figures');
	await page.getByRole('link', { name: 'Church workers' }).click();
	await expect(page.locator('main tbody tr')).toHaveCount(5);
});

test('a reader watches Christianity spread, takes over, and checks a source', async ({ page }) => {
	await page.clock.install();
	await page.goto('/');
	await page.getByRole('link', { name: 'Watch how Christianity spread' }).click();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const map = page.locator('#map');
	const place = map.getByRole('heading', { level: 2 });
	await expect(place).toHaveText('Jerusalem');
	await map.getByRole('button', { name: 'Play' }).click();
	await page.clock.runFor(4000);
	await expect(place).toHaveText('Antioch');
	await map.getByRole('button', { name: 'Next' }).click();
	await expect(place).toHaveText('Cyprus');
	await page.clock.runFor(8000);
	await expect(place).toHaveText('Cyprus');

	// A church that was lost shows as a hollow dot.
	await page
		.getByRole('listitem')
		.filter({ hasText: 'By 1000' })
		.getByRole('link', { name: 'Show on the map' })
		.click();
	await expect(place).toHaveText('Xi’an, China');
	await expect(map.locator('.hole.now')).toHaveCount(1);
	await expect(map.locator('.words .source')).toHaveAttribute('href', /^https:/);

	await map.getByRole('slider', { name: 'Move through time' }).press('End');
	await expect(place).toHaveText('The whole world');
	await map.getByRole('button', { name: 'Play again' }).click();
	await expect(place).toHaveText('Jerusalem');
});

test('a reader browses by region, opens one, and goes on to a country and the next', async ({
	page
}) => {
	await page.goto('/regions');
	await expect(page).toHaveURL(/\/countries\?by=region$/);
	const groups = page.locator('.groups > li');
	await expect(groups).toHaveCount(19);
	// Every country is in a group. One with no page yet opens its day of prayer.
	await expect(groups.locator('li a')).toHaveCount(199);
	await expect(page.getByRole('link', { name: 'Benin' })).toHaveAttribute('href', /\/pray\?day=/);
	await page.getByRole('link', { name: 'West Africa' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('West Africa');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(page.getByRole('group', { name: 'Map of West Africa' })).toBeVisible();
	await page.getByRole('heading', { name: 'Ghana' }).getByRole('link').click();
	const next = page.locator('#next');
	await expect(next.getByRole('link', { name: 'More of West Africa' })).toBeVisible();
	await expect(next.locator('h3 a').first()).toHaveText('Nigeria');
	await next.getByRole('link', { name: /^Next: Greece/ }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Greece');
	expect((await page.goto('/regions/atlantis'))?.status()).toBe(404);
});

test('countries can be grouped by tradition, size and need, and the last leads to the first', async ({
	page
}) => {
	await page.goto('/countries');
	const ways = page.getByRole('navigation', { name: 'Browse countries by' });
	const group = (name: string) => page.locator('.groups > li').filter({ hasText: name });
	await ways.getByRole('link', { name: 'Tradition' }).click();
	await expect(group('Mostly Orthodox').getByRole('link', { name: 'Ethiopia' })).toBeVisible();
	await ways.getByRole('link', { name: 'Size of the church' }).click();
	await expect(
		group('100 million Christians or more').getByRole('link', { name: 'Brazil' })
	).toBeVisible();
	await ways.getByRole('link', { name: 'Need' }).click();
	await expect(group('All three').getByRole('link', { name: 'Nigeria' })).toBeVisible();
	await page.goto('/countries?by=nonsense');
	await expect(page.locator('main li h2').first()).toHaveText('Argentina');
	await page.goto('/countries/zimbabwe');
	await expect(page.getByRole('link', { name: 'Next: Argentina' })).toBeVisible();
	await page.goto('/countries/nigeria/history');
	await page.getByRole('link', { name: /^Next:/ }).click();
	await expect(page).toHaveURL(/\/history$/);
});

test('a topic gathers facts, history and prayer from many countries', async ({ page, request }) => {
	await page.goto('/topics');
	await expect(page.locator('main img[alt]:not([alt=""])')).toHaveCount(9);
	await expect(page.locator('main .credit a[href^="https"]').first()).toBeVisible();
	await page.getByRole('link', { name: 'The Bible in every language' }).click();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const facts = page.locator('#facts li:visible');
	await expect(facts).toHaveCount(6);
	await expect(facts.first().locator('.source')).toHaveAttribute('href', /^https:/);
	await expect(page.locator('#history li').first()).toContainText('Armenia');
	await page.locator('#pray').getByRole('link', { name: 'India' }).click();
	await expect(page).toHaveURL(/\/countries\/india#pray$/);
	await page.goto('/topics/persecution');
	await expect(page.locator('#ranking li').first()).toContainText('North Korea');
	const dates = await page.locator('#history li > b').allTextContents();
	expect(dates.indexOf('Soviet years')).toBeGreaterThan(dates.indexOf('1915'));
	expect(dates.indexOf('Soviet years')).toBeLessThan(dates.indexOf('1921'));
	expect((await page.goto('/topics/nonsense'))?.status()).toBe(404);
	const sitemap = await (await request.get('/sitemap.xml')).text();
	expect(sitemap).not.toMatch(/\/(topics|regions)/);
});

test('every country card has a photo with its credit', async ({ page }) => {
	await page.goto('/countries');
	const cards = page.locator('main li');
	await expect(cards.first()).toBeVisible();
	const count = await cards.count();
	await expect(cards.locator('img[alt]:not([alt=""])')).toHaveCount(count);
	await expect(cards.getByText('Photo:')).toHaveCount(count);
	await page.getByRole('link', { name: 'Kenya', exact: true }).click();
	await expect(page).toHaveURL(/\/countries\/kenya$/);
});

test('a reader jumps to a part of a long country page', async ({ page }) => {
	await page.setViewportSize({ width: 390, height: 800 });
	await page.goto('/countries/nigeria');
	const jumps = page.getByRole('navigation', { name: 'On this page' });
	for (const link of await jumps.getByRole('link').all()) {
		const target = await link.getAttribute('href');
		await expect(page.locator(target!)).toHaveCount(1);
	}
	await jumps.getByRole('link', { name: 'Facts' }).click();
	await expect(page.getByRole('heading', { name: 'Facts you can use on Sunday' })).toBeInViewport();
	await expect(jumps).toBeInViewport();
});

test('a shared link carries a title, a description and a picture', async ({ page, request }) => {
	await page.goto('/countries/kenya');
	const content = (name: string) =>
		page.locator(`meta[property="og:${name}"]`).getAttribute('content');
	expect(await content('title')).toBe('Kenya');
	expect(await content('description')).toContain('86%');
	expect(await content('url')).toBe('https://church.observer/countries/kenya');
	const picture = await request.get(new URL((await content('image'))!).pathname);
	expect(picture.headers()['content-type']).toBe('image/jpeg');
	// An unfinished page has noindex, and no canonical address to contradict it.
	await page.goto('/countries/uganda');
	await expect(page.locator('link[rel=canonical]')).toHaveCount(0);
	await page.goto('/about?from=email');
	await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', /\/about$/);
});

test('a country page folds away the later facts, and a link to one opens them', async ({
	page
}) => {
	await page.goto('/countries/nigeria');
	const facts = page.locator('#facts li');
	await expect(facts.nth(5)).toBeVisible();
	await expect(facts.nth(6)).toBeHidden();
	await page
		.locator('#facts')
		.getByRole('button', { name: /Show all/ })
		.click();
	await expect(facts.nth(6)).toBeFocused();
	await expect(facts.last()).toBeVisible();
	await page.goto('/countries/kenya#fact-8');
	await expect(page.locator('#fact-8')).toBeInViewport();
});

test('a history shows photos with their credit, and marks the part being read', async ({
	page
}) => {
	await page.goto('/countries/ghana/history');
	const photos = page.locator('article figure');
	await expect(photos).toHaveCount(4);
	await expect(photos.getByText('Photo:')).toHaveCount(4);
	const contents = page.getByRole('navigation', { name: 'On this page' });
	await contents.getByRole('link', { name: 'Pentecost' }).click();
	await expect(contents.locator('[aria-current]')).toHaveText('Pentecost');
});

test('a child opens a country’s page, reads it and plays the quiz', async ({ page }) => {
	await page.goto('/countries/kenya');
	await page.getByRole('link', { name: 'Kenya for children' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Come and meet Kenya!');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(page.getByRole('img', { name: 'Map of Africa with Kenya shaded' })).toBeVisible();

	const questions = page.locator('main li').filter({ hasText: 'Question' });
	const count = await questions.count();
	expect(count).toBeGreaterThanOrEqual(5);
	await page.getByRole('button', { name: 'The finish line' }).click();
	await expect(page.getByText('Not this time. The answer is: The equator.')).toBeVisible();
	// The first answer counts.
	await page.getByRole('button', { name: 'The equator' }).click({ force: true });
	await expect(page.getByText('Yes, that’s right!')).toHaveCount(0);
	await page.getByRole('button', { name: 'Flamingos' }).click();
	await expect(page.getByText('Yes, that’s right!')).toHaveCount(1);
	for (let i = 2; i < count; i++) await questions.nth(i).getByRole('button').first().click();
	await expect(page.getByText(new RegExp(`^You got \\d out of ${count}\\.$`))).toBeVisible();
	await page.getByRole('button', { name: 'Play again' }).click();
	await expect(page.locator('[aria-pressed=true]')).toHaveCount(0);

	await page.locator('main').getByRole('link', { name: 'Ghana' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Come and meet Ghana!');
});

test('the children’s pages stay out of the sitemap until they are finished', async ({
	page,
	request
}) => {
	await page.goto('/children');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	expect(await (await request.get('/sitemap.xml')).text()).not.toContain('children');
	expect((await request.get('/countries/atlantis/children')).status()).toBe(404);
});

test('a reader makes a picture of a fact, with its source and the photo’s credit', async ({
	page,
	context
}) => {
	await context.grantPermissions(['clipboard-read', 'clipboard-write']);
	await page.goto('/facts?country=nigeria');
	await page.getByRole('link', { name: 'Make a picture' }).nth(1).click();
	await expect(page).toHaveURL(/countries\/nigeria\/share\?fact=1$/);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const picture = page.getByRole('img', { name: /^Nigeria had about 93 million Christians/ });
	const size = () =>
		picture.evaluate((img: HTMLImageElement) => [img.naturalWidth, img.naturalHeight]);
	await expect.poll(size).toEqual([1080, 1080]);

	await page.getByRole('link', { name: 'Tall, for stories and status' }).click();
	await expect.poll(size).toEqual([1080, 1920]);
	const download = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download the picture' }).click();
	expect((await download).suggestedFilename()).toBe('nigeria-fact-2-story.jpg');

	await page.getByRole('button', { name: 'Copy the words' }).click();
	const copied = await page.evaluate(() => navigator.clipboard.readText());
	expect(copied).toMatch(
		/Source: Pew.*https:.*Photo: .*https:.*church\.observer\/countries\/nigeria/s
	);
	await page.getByRole('link', { name: 'No photo' }).click();
	await expect(page.getByText('Photo: ')).toHaveCount(0);

	// Another fact keeps the shape and the choice of no photo.
	await page.getByRole('link', { name: 'Half of Nigeria’s people are under 18.' }).click();
	await expect(page).toHaveURL(/fact=5&shape=story&photo=none$/);
	await expect
		.poll(async () => page.getByRole('img', { name: /^Half of Nigeria/ }).count())
		.toBe(1);

	await page.goto('/countries/nigeria/share?fact=999&shape=toString&photo=nonsense');
	await expect(
		page.getByRole('img', { name: /^Nigeria is the only country in the world’s top ten/ })
	).toBeVisible();
});

test('a fact on a region or topic page makes a picture of that same fact', async ({ page }) => {
	for (const address of ['/regions/west-africa', '/topics/persecution']) {
		await page.goto(address);
		// Not the first: its place in this list and in its country's own list differ.
		const card = page
			.getByRole('listitem')
			.filter({ has: page.getByRole('link', { name: 'Make a picture' }) })
			.nth(3);
		const words = (await card.locator('p').textContent())!.trim();
		await card.getByRole('link', { name: 'Make a picture' }).click();
		await expect(page).toHaveURL(/\/countries\/[a-z-]+\/share\?fact=\d+$/);
		await expect(page.getByRole('img', { name: words, exact: true })).toBeVisible();
	}
});

for (const { code, name, unchecked } of [
	{ code: 'fr', name: 'Français', unchecked: 'Personne ne l’a encore relue' },
	{ code: 'es', name: 'Español', unchecked: 'Nadie la ha revisado todavía' },
	{ code: 'pt', name: 'Português', unchecked: 'Ninguém a revisou ainda' }
]) {
	test(`a reader changes to ${name} and back, and unchecked pages stay out of search engines`, async ({
		page,
		request
	}) => {
		const menu = page.locator('nav details').filter({ hasText: name });
		await page.goto('/countries/kenya');
		await expect(page.locator('link[rel=alternate][hreflang]')).toHaveCount(0);
		await menu.locator('summary').click();
		await menu.getByRole('link', { name }).click();
		await expect(page).toHaveURL(`/${code}/countries/kenya`);
		await expect(page.locator('html')).toHaveAttribute('lang', code);
		await expect(page.getByText(unchecked)).toBeVisible();
		await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
		await menu.locator('summary').click();
		await menu.getByRole('link', { name: 'English' }).click();
		await expect(page).toHaveURL('/countries/kenya');

		// A page that isn't in this language leads to its home page.
		await page.goto('/countries/uganda');
		await menu.locator('summary').click();
		await menu.getByRole('link', { name }).click();
		await expect(page).toHaveURL(new RegExp(`/${code}/?$`));
		expect(await (await request.get('/sitemap.xml')).text()).not.toMatch(
			new RegExp(`church\\.observer/${code}[/<]`)
		);
	});

	test(`no link on the main ${name} pages leads to an empty or missing page`, async ({
		page,
		request
	}) => {
		const seen = new Set<string>();
		for (const path of [
			'',
			'/countries',
			'/countries/kenya',
			'/countries/kenya/history',
			'/pray',
			'/topics/persecution',
			'/regions/east-africa',
			'/news/how-we-check',
			'/photos',
			'/church-map'
		]) {
			await page.goto(`/${code}${path}`);
			const links = await page
				.locator('a[href^="/"]')
				.evaluateAll((all) =>
					all.filter((a) => !a.closest('nav details')).map((a) => a.getAttribute('href')!)
				);
			for (const link of links) seen.add(link.split('#')[0]);
		}
		expect(seen.size).toBeGreaterThan(20);
		for (const link of seen) {
			expect(link).toMatch(new RegExp(`^/${code}(/|\\?|$)`));
			expect((await request.get(link)).status(), link).toBe(200);
			expect(link).not.toMatch(
				/^\/[a-z]{2}\/(guides|articles|children|learn|glossary|family-tree|spread|on-this-day|church-calendar|follow|ask|news(?!\/how-we-check))/
			);
		}
	});
}

test('photos open on the whole screen, and Back returns to the wall', async ({ page }) => {
	await page.goto('/photos');
	await page.waitForLoadState('networkidle');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const tile = page.locator('main li a:has(img)').first();
	const address = await tile.getAttribute('href');
	await tile.click();
	const viewer = page.getByRole('dialog', { name: 'Photo viewer' });
	await expect(viewer).toContainText('Photo:');
	expect(new URL(page.url()).pathname).toBe(address);
	await page.keyboard.press('ArrowRight');
	await expect(viewer).toContainText('2 of');
	expect(new URL(page.url()).pathname).not.toBe(address);
	await page.goBack();
	await expect(viewer).toBeHidden();
	expect(new URL(page.url()).pathname).toBe('/photos');

	// The same address opens the photo's own page.
	await page.goto(address!);
	await expect(page.locator('article')).toContainText('Photo:');
});

test('choosing an album and a place shows those photos', async ({ page }) => {
	await page.goto('/photos');
	await page.waitForLoadState('networkidle');
	await page.getByRole('navigation', { name: 'Albums' }).getByText('Choirs and song').click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Choirs and song');
	await page.getByLabel('Place').selectOption('east-africa');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Choirs and song: East Africa');
	await expect(page).toHaveURL('/photos?album=singing&place=east-africa');
});

test('every language has every word of the menus and buttons', () => {
	// A missing one would be shown in English.
	const keys = (language: string) =>
		Object.keys(JSON.parse(readFileSync(`messages/${language}.json`, 'utf8'))).sort();
	for (const file of readdirSync('messages')) {
		expect(keys(file.replace('.json', '')), file).toEqual(keys('en'));
	}
});

test('a shared link shows the page’s own photo, with its credit', async ({ page, request }) => {
	const picture = async (path: string) => {
		await page.goto(path);
		const address = await page.locator('meta[property="og:image"]').getAttribute('content');
		return new URL(address!).pathname + new URL(address!).search;
	};
	const kenya = await picture('/countries/kenya');
	expect(kenya).toMatch(/^\/share\/kenya\/.+\.jpg$/);
	const response = await request.get(kenya);
	expect(response.headers()['content-type']).toBe('image/jpeg');
	// A page with no photo of its own is shared under our name.
	expect(await picture('/compare')).toBe('/share.png');
	// So is a photo whose credit is in letters our fonts lack: it is never shown without one.
	const plain = await request.get('/share/south-korea/gwacheon-christmas-choir.jpg', {
		maxRedirects: 0
	});
	expect(plain.headers().location).toBe('/share.png');
	expect((await request.get('/share/kenya/none.jpg')).status()).toBe(404);
});

test('the rows of cards on the home page scroll sideways on a phone', async ({ page }) => {
	await page.setViewportSize({ width: 390, height: 844 });
	await page.goto('/');
	const rows = page.locator('ul.row');
	expect(await rows.count()).toBeGreaterThan(2);
	for (const row of await rows.all())
		expect(await row.evaluate((el) => el.scrollWidth > el.clientWidth)).toBe(true);
	// The page itself must not.
	expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
		true
	);
});

test('a country fits on one page to download, with every word written beside it', async ({
	page
}) => {
	await page.goto('/countries/united-states');
	await page.getByRole('link', { name: 'Get it on one page' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('United States on one page');
	const picture = page.getByRole('img', { name: /^The church in the United States, as a picture/ });
	await expect(picture).toBeVisible();
	const [width, height] = await picture.evaluate((img: HTMLImageElement) => [
		img.naturalWidth,
		img.naturalHeight
	]);
	expect(height / width).toBeCloseTo(297 / 210, 2);
	await expect(page.getByText('The Methodist Episcopal Church is formed.')).toBeVisible();
	const saved = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download the picture' }).click();
	expect((await saved).suggestedFilename()).toBe('united-states-infographic.jpg');
});

test('a number on a drawing leads to what it means', async ({ page }) => {
	await page.goto('/infographics');
	await page.getByRole('link', { name: /Inside an Orthodox church/ }).click();
	await page.getByRole('link', { name: '3. The dome' }).click();
	await expect(page).toHaveURL(/#step-3$/);
	await expect(page.getByRole('heading', { name: 'The dome' })).toBeInViewport();
});

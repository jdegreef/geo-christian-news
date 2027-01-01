import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';

// One of each kind of page. Add any new kind here.
const PAGES = [
	'/',
	'/about',
	'/articles',
	'/articles/athanasius-of-alexandria',
	'/articles/council-of-chalcedon',
	'/articles/didache',
	'/bible-translation',
	'/chart-builder',
	'/chart-builder?m=pressure&c=nigeria&c=kenya',
	'/charts',
	'/charts?chart=country',
	'/articles/manila',
	'/articles/sunday-lagos-cathedral',
	'/ask',
	'/ask?q=How+many+Christians+are+in+Kenya',
	'/ask?q=Who+was+Samuel+Ajayi+Crowther',
	'/children',
	'/church-calendar',
	'/church-map',
	'/churches',
	'/cities',
	'/church-map?name=Grace+Church&c=kenya&c=malta&c=nepal',
	'/compare',
	'/countries',
	'/countries?by=region',
	'/countries?by=tradition',
	'/countries?by=size',
	'/countries?by=need',
	'/countries/kenya',
	'/countries/kenya/children',
	'/countries/kenya/handout',
	'/countries/kenya/history',
	'/countries/kenya/infographic',
	'/countries/kenya/pack',
	'/countries/kenya/prayer-sheet',
	'/countries/malawi',
	'/data',
	'/downloads',
	'/embed/chart?m=births&c=kenya&c=italy&world=1&view=time',
	'/embed/country/kenya',
	'/embed/people/home',
	'/embed/regions',
	'/facts',
	'/family-tree',
	'/facts?country=kenya',
	'/facts/library?q=revival',
	'/facts?topic=growth',
	'/freedom',
	'/freedom/kenya',
	'/freedom/north-korea',
	'/follow?c=kenya',
	'/follow/confirm?token=nonsense',
	'/news/week/confirm?token=nonsense',
	'/great-churches',
	'/glossary',
	'/guides',
	'/guides/church-of-the-east',
	'/guides/catholic',
	'/guides/martyrs-and-witnesses',
	'/guides/mission-trips',
	'/guides/how-the-bible-reached-us',
	'/guides/catholic-orthodox-and-protestant',
	'/guides/christians-of-the-middle-east',
	'/guides/new-here',
	'/guides/church-in-the-west',
	'/hundred',
	'/guides/why-plateau-is-attacked',
	'/infographics',
	'/infographics/orthodox-church',
	'/infographics/bible-translation',
	'/learn',
	'/learn/church-history',
	'/learn/church-history/2',
	'/learn/church-history/9',
	'/learn/one-church/1',
	'/learn/one-church/print',
	'/learn/quizzes/which-country',
	'/learn/paths/pastors',
	'/learn/story-of-the-church/kit',
	'/learn/story-of-the-church/9',
	'/learn/story-of-the-church/9/handout',
	'/learn/church-in-asia/1',
	'/learn/understanding-persecution/3',
	'/learn/reading',
	'/learn/family/colour-the-world',
	'/learn/family/draw-a-church',
	'/learn/family/match-the-church',
	'/learn/family/prayer-passport',
	'/learn/family/put-it-in-order',
	'/learn/family/secret-message',
	'/learn/family/table-talk',
	'/learn/family/word-search',
	'/mission-moment',
	'/missionaries',
	'/needs',
	'/needs?show=poverty',
	'/news',
	'/news/behind',
	'/news/good',
	'/news/how-we-check',
	'/news/timelines',
	'/news/timelines/plateau-violence',
	'/news/week',
	'/on-this-day',
	'/on-this-day/1',
	'/persecution',
	'/persecution/compare?a=iran&b=nigeria',
	'/persecution/countries',
	'/persecution/countries/iran',
	'/persecution/countries/nicaragua',
	'/persecution/day-of-prayer',
	'/persecution/day-of-prayer/handout',
	'/persecution/history',
	'/persecution/how-to-help',
	'/persecution/organisations',
	'/persecution/pray',
	'/persecution/pray/print',
	'/persecution/report',
	'/persecution/share',
	'/persecution/violence',
	'/photos',
	'/photos?album=singing&place=east-africa',
	'/photos/kenya/voi-st-peters',
	'/pray',
	'/pray/calendar',
	'/pray/confirm?token=nonsense',
	'/rankings',
	'/regions/west-africa',
	'/report?page=/countries/kenya',
	'/search?q=kenya',
	'/spread',
	'/then-and-now',
	'/then-and-now/kenya',
	'/sundays',
	'/mission-organizations',
	'/topics',
	'/topics/persecution',
	'/worship',
	'/worship/songs',
	'/worship/lords-prayer',
	'/photo-essays',
	'/photo-essays/holy-week',
	'/fr',
	'/fr/countries',
	'/fr/countries/kenya',
	'/fr/countries/kenya/history',
	'/fr/pray',
	'/fr/topics/persecution',
	'/es',
	'/es/countries/kenya',
	'/es/countries/kenya/history',
	'/es/pray',
	'/pt',
	'/pt/countries/kenya',
	'/pt/countries/kenya/history',
	'/pt/pray',
	'/countries/atlantis'
];

async function problems(page: Page) {
	// The checker can't judge words over a picture, so take away the paper grain and the thin
	// drawn lines. What is left is each page's plain colours.
	await page.addStyleTag({
		content: '* { --grain: none !important } footer::before { display: none !important }'
	});
	const { violations } = await new AxeBuilder({ page }).analyze();
	return violations.flatMap(({ id, nodes }) =>
		nodes.map((node) => `${id}: ${node.html.slice(0, 150)} ${node.failureSummary}`)
	);
}

// The security policy keeps added styles out of the page, so the checks step around it.
test.use({ bypassCSP: true, contextOptions: { reducedMotion: 'reduce' } });

for (const colorScheme of ['light', 'dark'] as const) {
	test.describe(`in ${colorScheme} colours`, () => {
		test.use({ colorScheme });
		for (const path of PAGES) {
			test(`${path} can be read by everyone`, async ({ page }) => {
				const response = await page.goto(path);
				// An error page passes easily, so be sure this is the page itself.
				expect(response?.status()).toBe(path === '/countries/atlantis' ? 404 : 200);
				await page.locator('details').evaluateAll((all) => {
					for (const details of all as HTMLDetailsElement[]) details.open = true;
				});
				expect(await problems(page)).toEqual([]);
			});
		}
	});
}

test('no page needs sideways scrolling on a small screen or at 400% zoom', async ({ page }) => {
	await page.setViewportSize({ width: 320, height: 640 });
	for (const path of PAGES) {
		await page.goto(path);
		const width = await page.evaluate(() => document.documentElement.scrollWidth);
		expect(width, path).toBeLessThanOrEqual(320);
	}
});

test('the open search is announced, and passes the same checks', async ({ page }) => {
	await page.goto('/');
	await page.waitForLoadState('networkidle');
	const button = page.getByRole('link', { name: 'Search', exact: true });
	await button.focus();
	await page.keyboard.press('Enter');
	const dialog = page.getByRole('dialog', { name: 'Search Church Observer' });
	await dialog.getByRole('combobox').fill('kenya');
	await expect(dialog.getByRole('status').filter({ hasText: /Results: \d+/ })).toHaveCount(1);
	expect(await problems(page)).toEqual([]);
	await page.keyboard.press('Escape');
	await expect(button).toBeFocused();
});

test('a screen reader hears each photo the reader moves to', async ({ page }) => {
	await page.goto('/');
	await page.getByRole('button', { name: 'Next photo' }).click();
	const showing = page.locator('main img[aria-hidden=false]');
	// The picture changes once the next photo has arrived.
	await expect(showing).not.toHaveAttribute('data-place', '0');
	const alt = await showing.getAttribute('alt');
	await expect(page.locator('main [aria-live=polite]').first()).toHaveText(alt!);
});

test('the keyboard keeps its place at the end of the spread map', async ({ page }) => {
	await page.goto('/spread');
	await page.waitForLoadState('networkidle');
	const map = page.locator('#map');
	await map.getByRole('slider').press('End');
	await map.getByRole('slider').press('ArrowLeft');
	const next = map.getByRole('button', { name: 'Next' });
	await next.focus();
	await next.press('Enter');
	await expect(next).toHaveAttribute('aria-disabled', 'true');
	await expect(next).toBeFocused();
});

test('every country on the needs map is also in a table', async ({ page }) => {
	await page.goto('/needs');
	await page.getByText('Every country on the map').click();
	const row = page.getByRole('row').filter({ hasText: 'Afghanistan' });
	await expect(row).toContainText('at least two needs');
});

test('the comparison’s links stay in view when reached with the keyboard', async ({ page }) => {
	await page.setViewportSize({ width: 390, height: 700 });
	await page.goto('/compare');
	const table = page.getByRole('region', { name: 'Side by side' });
	const links = table.locator('thead a');
	await links.last().focus();
	for (let i = await links.count(); i > 1; i--) await page.keyboard.press('Shift+Tab');
	await expect(links.first()).toBeFocused();
	const names = (await table.locator('thead th').first().boundingBox())!;
	const link = (await links.first().boundingBox())!;
	expect(link.x).toBeGreaterThanOrEqual(names.x + names.width);
});

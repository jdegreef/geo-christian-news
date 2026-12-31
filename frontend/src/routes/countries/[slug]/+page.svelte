<script lang="ts">
	import Compare from '#lib/Compare.svelte';
	import FactList from '#lib/FactList.svelte';
	import Gallery from '#lib/Gallery.svelte';
	import CountryCharts from '#lib/CountryCharts.svelte';
	import HundredPeople from '#lib/HundredPeople.svelte';
	import JumpNav from '#lib/JumpNav.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import PrayerWeek from '#lib/PrayerWeek.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import WhereNext from '#lib/WhereNext.svelte';
	import { localDay } from '#lib/dates.svelte.ts';
	import { hasSection } from '#lib/languages.ts';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { hundred } from '#lib/slides/pack.ts';
	import type { Figure, Source } from '#lib/types.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const folder = $derived(`${PHOTOS}/${country.slug}`);
	const lead = $derived(country.photos.at(0));
	const gallery = $derived(country.photos.slice(1));
	const people = $derived(hundred(country));

	const follow = $derived(data.follow && hasSection('/follow', getLocale()));
	const number = $derived(new Intl.NumberFormat(getLocale(), { notation: 'compact' }));
	/** Churchgoing among all Christians or, where no survey gives that, in one tradition. */
	const weekly: Record<string, typeof m.weekly_churchgoers> = {
		weekly_churchgoers: m.weekly_churchgoers,
		weekly_orthodox: m.weekly_orthodox,
		weekly_catholics: m.weekly_catholics
	};
	const hasWeekly = $derived(country.figures.some((f) => f.measure in weekly));
	const order = [
		'christians',
		...Object.keys(weekly),
		'christian_share',
		'christian_growth',
		'muslim_growth'
	];
	/** The chart of religions, from the same source, already draws the past and the projection. */
	const drawn = $derived(data.charts.religions);
	const inChart = (f: Figure) =>
		f.measure === 'christian_share' &&
		f.year !== 2020 &&
		drawn?.years.some(({ year }) => year === f.year) &&
		drawn.sources.some(({ key }) => key === f.source.key);
	const numbers = $derived(
		country.figures
			.filter((f) => !inChart(f))
			.toSorted((a, b) => order.indexOf(a.measure) - order.indexOf(b.measure))
			.flatMap((f) => {
				const year = String(f.year);
				switch (f.measure) {
					case 'christians':
						return {
							f,
							value: number.format(f.value),
							label: m.christians({ year })
						};
					case 'weekly_churchgoers':
					case 'weekly_orthodox':
					case 'weekly_catholics':
						return {
							f,
							value: percent(f.value),
							label: weekly[f.measure]({ year })
						};
					case 'christian_share':
						return {
							f,
							value: percent(f.value),
							label: f.projection ? m.projected_share({ year }) : m.christian_share({ year })
						};
					case 'christian_growth':
						return {
							f,
							value: `+${percent(f.value)}`,
							label: m.christian_growth({ year })
						};
					case 'muslim_growth':
						return {
							f,
							value: `+${percent(f.value)}`,
							label: m.muslim_growth({ year })
						};
					default:
						return [];
				}
			})
	);

	/** The first things to know. Every source's figure is here, so none is chosen over another. */
	const glance = $derived([
		...numbers.filter(
			({ f }) =>
				f.measure === 'christians' ||
				f.measure in weekly ||
				(f.measure === 'christian_share' && !f.projection && f.year >= 2020)
		),
		...country.figures
			.filter((f) => f.measure === 'pressure')
			.map((f) => ({
				f,
				value: number.format(f.value),
				label: m.pressure_score({ year: String(f.year) })
			}))
	]);

	const lifeOrder = [
		'population',
		'child_share',
		'life_expectancy',
		'literacy',
		'urban_share',
		'internet_share'
	];
	const life = $derived(
		country.figures
			.toSorted((a, b) => lifeOrder.indexOf(a.measure) - lifeOrder.indexOf(b.measure))
			.flatMap((f) => {
				const year = String(f.year);
				const value = percent(f.value);
				switch (f.measure) {
					case 'population':
						return {
							f,
							value: number.format(f.value),
							label: m.population({ year })
						};
					case 'child_share':
						return { f, value, label: m.child_share({ year }) };
					case 'urban_share':
						return { f, value, label: m.urban_share({ year }) };
					case 'internet_share':
						return { f, value, label: m.internet_share({ year }) };
					case 'literacy':
						return { f, value, label: m.literacy({ year }) };
					case 'life_expectancy':
						return {
							f,
							value: new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }).format(
								f.value
							),
							label: m.life_expectancy({ year })
						};
					default:
						return [];
				}
			})
	);

	const sources = $derived([
		...new Map<string, Source>(
			[
				...country.figures.map((f) => f.source),
				...country.state.flatMap((line) => line.sources),
				...[...country.history, ...country.facts].map((line) => line.source)
			].map((source) => [source.key, source])
		).values()
	]);

	/** Two pages of one publisher under a line are numbered, so that each link has its own name. */
	function publisher(sources: Source[], n: number) {
		const name = sources[n].publisher;
		const before = sources.slice(0, n).filter((s) => s.publisher === name).length;
		return before ? `${name} (${before + 1})` : name;
	}

	const state = $derived(
		[
			{ aspect: 'churches', title: m.state_churches() },
			{ aspect: 'growth', title: m.state_growth() },
			{ aspect: 'challenges', title: m.state_challenges() },
			{ aspect: 'hope', title: m.state_hope() }
		]
			.map((part) => ({ ...part, lines: country.state.filter((l) => l.aspect === part.aspect) }))
			.filter((part) => part.lines.length)
	);

	const jumps = $derived(
		[
			{ id: 'history', text: m.search_history(), show: country.history.length },
			{ id: 'numbers', text: m.numbers(), show: true },
			{ id: 'state', text: m.state_jump(), show: state.length },
			{ id: 'photos', text: m.photos(), show: gallery.length },
			{ id: 'news', text: m.nav_news(), show: country.stories.length },
			{ id: 'pray', text: m.nav_pray(), show: country.prayers.length },
			{ id: 'articles', text: m.articles(), show: country.articles.length },
			{ id: 'facts', text: m.nav_facts(), show: country.facts.length },
			{ id: 'compare', text: m.nav_compare(), show: true },
			{ id: 'sources', text: m.sources(), show: true }
		].filter((jump) => jump.show)
	);

	const today = localDay(() => data.day);
</script>

{#snippet tiles(items: typeof numbers)}
	<ul class="tiles">
		{#each items as n (n.label)}
			<li>
				<b>{n.value}</b>
				<span>{n.label}</span>
				<a class="source" href={n.f.source.url}>{n.f.source.publisher}</a>
			</li>
		{/each}
	</ul>
{/snippet}

<PageHead
	title={country.name}
	description={country.summary}
	listed={country.finished}
	photo={country.photos[0]}
/>

{#snippet words()}
	<h1 class="country">{country.name}</h1>
	{#if country.headline}<p class="headline">{country.headline}</p>{/if}
{/snippet}

{#if lead}
	<PhotoHero photos={[lead]} {folder} children={words} tall part />
{:else}
	<section class="band"><div class="plain col">{@render words()}</div></section>
{/if}

<JumpNav items={jumps} />

<section class="intro col">
	{#if glance.length}
		<div class="glance">
			<h2>{m.articles_facts()}</h2>
			<dl>
				{#each glance as { f, value, label } (f.measure + f.year + f.source.key)}
					<div>
						<dt>{label}</dt>
						<dd>
							<b>{value}</b>
							<a class="source" href={f.source.url}>{f.source.publisher}</a>
						</dd>
					</div>
				{/each}
			</dl>
			{#if country.facts.length}
				<p class="small muted">{m.glance_note()} <a href="#facts">{m.glance_facts()}</a></p>
			{/if}
		</div>
	{/if}
	<div>
		{#if country.summary}<p class="summary">{country.summary}</p>{/if}
		<div class="actions">
			<a class="btn" href={localizeHref(`/countries/${country.slug}/pack`)}>{m.pack_get()}</a>
			{#if country.has_childrens_page}
				<a class="btn" href={localizeHref(`/countries/${country.slug}/children`)}>
					{m.children_link({ name: country.name })}
				</a>
			{/if}
			{#if follow}
				<a class="btn" href={localizeHref(`/follow?c=${country.slug}`)}>
					{m.follow_country({ name: country.name })}
				</a>
			{/if}
		</div>
	</div>
</section>

{#if country.history.length}
	<section id="history" class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.history()}</h2>
				{#if country.has_history_page}
					<a href={localizeHref(`/countries/${country.slug}/history`)}>{m.history_read()}</a>
				{/if}
			</div>
			<ol class="time">
				{#each country.history as line, i (line.text)}
					<li id="history-{i}">
						<b>{line.label}</b>
						<p>
							<Linked words={line.words} />
							<a class="source" href={line.source.url}>{line.source.publisher}</a>
						</p>
					</li>
				{/each}
			</ol>
		</div>
	</section>
{/if}

<section id="numbers" class="section">
	<div class="col">
		<div class="section-head"><h2>{m.numbers()}</h2></div>
		<div class="numbers">
			{#if people}
				<div class="card people">
					<HundredPeople name={country.name} christian={people[0].value} muslim={people[1].value} />
				</div>
			{/if}
			{@render tiles(numbers)}
		</div>
		<p class="small muted meaning">
			{m.christian_meaning()}
			{hasWeekly ? m.churchgoers_note() : m.churchgoers_unknown()}
		</p>
		{#if life.length}
			<h3 class="life">{m.life_in({ name: country.name })}</h3>
			{@render tiles(life)}
		{/if}
		<CountryCharts charts={data.charts} />
		{#if hasSection('/data', getLocale())}
			<p class="more-numbers">
				<a class="btn" href={localizeHref(`/then-and-now/${country.slug}`)}>{m.numbers_then()}</a>
				<a class="btn" href={localizeHref(`/freedom/${country.slug}`)}>{m.numbers_freedom()}</a>
				<a class="btn" href={localizeHref(`/facts/library?country=${country.slug}`)}>
					{m.library_title()}
				</a>
			</p>
		{/if}
	</div>
</section>

{#if state.length}
	<section id="state" class="section band">
		<div class="col">
			<div class="section-head"><h2>{m.state()}</h2></div>
			<div class="state">
				{#each state as part (part.aspect)}
					<div id="state-{part.aspect}">
						<h3>{part.title}</h3>
						{#each part.lines as line, i (i)}
							<p>
								<Linked words={line.text} />
								{#each line.sources as source, n (source.key)}
									<a class="source" href={source.url} title={source.title}>
										{publisher(line.sources, n)}
									</a>{' '}
								{/each}
							</p>
						{/each}
					</div>
				{/each}
			</div>
		</div>
	</section>
{/if}

{#if gallery.length}
	<section id="photos" class="section">
		<div class="col">
			<div class="section-head"><h2>{m.gallery()}</h2></div>
			<Gallery photos={gallery} label={m.gallery()} />
		</div>
	</section>
{/if}

{#if country.stories.length}
	<section id="news" class="section band">
		<div class="col">
			<div class="section-head">
				<h2>{m.news()}</h2>
				<a href={localizeHref(`/news?country=${country.slug}`)}>
					{m.news_country_link({ name: country.name })}
				</a>
			</div>
			<StoryList stories={country.stories.slice(0, 3)} />
		</div>
	</section>
{/if}

{#if country.prayers.length}
	<section id="pray" class={['section', { band: !country.stories.length }]}>
		<div class="col">
			<div class="section-head"><h2>{m.pray()}</h2></div>
			<PrayerWeek prayers={country.prayers} today={today.weekday} linkable />
		</div>
	</section>
{/if}

{#if country.articles.length}
	<section id="articles" class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.articles_country({ name: country.name })}</h2>
				<a href={localizeHref('/articles')}>{m.articles_all()}</a>
			</div>
			<PictureCards guides={country.articles} under="/articles" />
		</div>
	</section>
{/if}

{#if country.worship.length}
	<section id="worship" class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.worship_country({ name: country.name })}</h2>
				<a href={localizeHref('/worship')}>{m.worship_title()}</a>
			</div>
			<ul class="worship">
				{#each country.worship as { key, title, page_key, page_title } (page_key + key)}
					<li>
						<a href="{localizeHref(`/worship/${page_key}`)}#{key}">{title}</a>
						<span class="small muted">{page_title}</span>
					</li>
				{/each}
			</ul>
		</div>
	</section>
{/if}

{#if country.facts.length}
	<section id="facts" class="section band">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.facts()}</h2>
					<p class="muted">{m.facts_intro()}</p>
				</div>
				{#if country.has_infographic}
					<a href={localizeHref(`/countries/${country.slug}/infographic`)}>{m.info_get()}</a>
				{/if}
				<a href={localizeHref('/facts')}>{m.facts_more()}</a>
			</div>
			<FactList facts={country.facts} slug={country.slug} linkable limit={6} />
		</div>
	</section>
{/if}

<section id="compare" class="section">
	<div class="col">
		<div class="section-head">
			<h2>{m.compare()}</h2>
			<a href={localizeHref('/compare')}>{m.see_compare()}</a>
		</div>
		<Compare countries={data.countries} current={country.slug} />
	</div>
</section>

<section id="sources" class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.sources()}</h2>
				<p class="small muted">{m.sources_note()}</p>
			</div>
		</div>
		<details>
			<summary>{m.sources_show({ n: String(sources.length) })}</summary>
			<ul class="sources">
				{#each sources as source (source.key)}
					<li><a class="source" href={source.url}>{source.publisher}, {source.title}</a></li>
				{/each}
			</ul>
		</details>
	</div>
</section>

<WhereNext {...data.where} region={country.region} />

<style>
	.plain {
		padding-block: 3.5rem;
	}
	h1.country {
		font-size: clamp(3.25rem, 10vw, 7rem);
		line-height: 1;
	}
	.headline {
		max-width: 32ch;
		margin-block-start: 1rem;
		font: 500 clamp(1.25rem, 2.4vw, 1.75rem) / 1.35 var(--font-display);
	}
	.intro {
		display: grid;
		gap: 2rem 4rem;
		padding-block-start: clamp(2rem, 6vw, 5rem);
	}
	.summary {
		max-width: 40ch;
		font: 400 clamp(1.375rem, 2.6vw, 1.875rem) / 1.45 var(--font-display);
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 1.75rem;
	}
	.glance p {
		margin-block-start: 0.75rem;
	}
	.glance h2 {
		font-size: var(--fs-h3);
	}
	.glance dl > div {
		display: grid;
		grid-template-columns: minmax(0, 1fr) auto;
		gap: 1rem;
		align-items: center;
		padding-block: 0.65rem;
		border-block-end: 1px solid var(--border);
	}
	.glance dt {
		line-height: 1.4;
	}
	.glance dd {
		display: grid;
		justify-items: end;
		margin: 0;
		text-align: end;
	}
	.glance b {
		font: 600 1.75rem / 1.2 var(--font-display);
		letter-spacing: -0.02em;
	}
	/* The words first on a wide screen, and the facts first on a phone. */
	@media (min-width: 900px) {
		.intro:has(.glance) {
			grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
		}
		.glance {
			order: 1;
		}
	}
	.numbers {
		display: grid;
		gap: 1.25rem;
	}
	.more-numbers {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 2rem;
	}
	.people {
		padding: 1.25rem;
	}
	@media (min-width: 900px) {
		.numbers:has(.people) {
			grid-template-columns: 1fr 1.6fr;
		}
	}
	.tiles {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(9rem, 100%), 1fr));
		gap: 1.25rem;
	}
	.meaning {
		max-width: 65ch;
		margin-block-start: 1rem;
	}
	.life {
		margin-block: 2rem 0.9rem;
	}
	.tiles li {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
		padding: 1.25rem 1rem;
		border-radius: var(--radius-card);
		border: 1px solid var(--border);
		background: var(--surface);
		text-align: center;
		line-height: 1.4;
	}
	.tiles b {
		font: 600 2.25rem / 1.1 var(--font-display);
		letter-spacing: -0.02em;
	}
	.tiles .source {
		margin-block-start: auto;
		padding-block-start: 0.35rem;
	}
	.state {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(24rem, 100%), 1fr));
		gap: 2rem 3rem;
	}
	.state p {
		margin-block-start: 0.75rem;
	}
	.time {
		max-width: 52rem;
	}
	.time li {
		display: grid;
		grid-template-columns: 5.5rem minmax(0, 1fr);
		gap: 1rem;
		align-items: baseline;
		padding-block: 1rem;
		border-block-start: 1px solid var(--border);
	}
	.time b {
		color: var(--hue-ochre);
		font: 600 var(--fs-h3) / 1.2 var(--font-display);
	}
	summary {
		padding-block: 0.6rem;
		font-weight: 600;
		cursor: pointer;
	}
	.sources li {
		padding-block: 0.4rem;
		overflow-wrap: anywhere;
	}
	/* The line a search result or a shared link points at. */
	li:target,
	.state > :target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
	.worship {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(17rem, 100%), 1fr));
		gap: 1rem 1.5rem;
	}
	.worship a {
		display: block;
		font-weight: 600;
	}
</style>

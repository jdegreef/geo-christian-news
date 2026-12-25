<script lang="ts">
	import Compare from '#lib/Compare.svelte';
	import Gallery from '#lib/Gallery.svelte';
	import HundredPeople from '#lib/HundredPeople.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PrayerWeek from '#lib/PrayerWeek.svelte';
	import { localWeekday, shortDate } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { figure, type Line, type Source } from '#lib/types.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const folder = $derived(`/photos/${country.slug}`);
	const lead = $derived(country.photos.at(0));
	const gallery = $derived(country.photos.slice(1));
	const share = $derived(figure(country.figures, 'christian_share', 2020));
	const muslims = $derived(figure(country.figures, 'muslim_share', 2020));

	const number = $derived(new Intl.NumberFormat(getLocale(), { notation: 'compact' }));
	const order = ['christians', 'christian_share', 'christian_growth', 'muslim_growth'];
	const numbers = $derived(
		country.figures
			.toSorted((a, b) => order.indexOf(a.measure) - order.indexOf(b.measure))
			.flatMap((f) => {
				const year = String(f.year);
				switch (f.measure) {
					case 'christians':
						return {
							f,
							hue: 'indigo',
							value: number.format(f.value),
							label: m.christians({ year })
						};
					case 'christian_share':
						return {
							f,
							hue: 'slate',
							value: `${f.value}%`,
							label: f.projection ? m.projected_share({ year }) : m.christian_share({ year })
						};
					case 'christian_growth':
						return {
							f,
							hue: 'cypress',
							value: `+${f.value}%`,
							label: m.christian_growth({ year })
						};
					case 'muslim_growth':
						return { f, hue: 'ochre', value: `+${f.value}%`, label: m.muslim_growth({ year }) };
					default:
						return [];
				}
			})
	);

	const percent = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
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
				const value = `${percent.format(f.value)}%`;
				switch (f.measure) {
					case 'population':
						return {
							f,
							hue: 'indigo',
							value: number.format(f.value),
							label: m.population({ year })
						};
					case 'child_share':
						return { f, hue: 'ochre', value, label: m.child_share({ year }) };
					case 'urban_share':
						return { f, hue: 'slate', value, label: m.urban_share({ year }) };
					case 'internet_share':
						return { f, hue: 'cypress', value, label: m.internet_share({ year }) };
					case 'literacy':
						return { f, hue: 'indigo', value, label: m.literacy({ year }) };
					case 'life_expectancy':
						return {
							f,
							hue: 'oxblood',
							value: percent.format(f.value),
							label: m.life_expectancy({ year })
						};
					default:
						return [];
				}
			})
	);

	const sources = $derived([
		...new Map<string, Source>(
			[...country.figures, ...country.history, ...country.facts].map((x) => [
				x.source.key,
				x.source
			])
		).values()
	]);

	const weekday = localWeekday(() => data.weekday);

	let copied = $state<string>();
	let blocked = $state(false);
	async function copy({ text, source }: Line) {
		try {
			await navigator.clipboard.writeText(
				`${text}\n${m.source()}: ${source.publisher}, ${source.title}, ${source.url}`
			);
			copied = text;
			blocked = false;
		} catch {
			copied = undefined;
			blocked = true;
		}
	}
</script>

{#snippet tiles(items: typeof numbers)}
	<ul class="tiles">
		{#each items as n (n.label)}
			<li style:--ink="var(--hue-{n.hue})" style:--ground="var(--hue-{n.hue}-soft)">
				<b>{n.value}</b>
				<span>{n.label}</span>
				<a class="source" href={n.f.source.url}>{n.f.source.publisher}</a>
			</li>
		{/each}
	</ul>
{/snippet}

<PageHead title={country.name} description={country.summary} listed={country.finished} />

{#snippet words()}
	{#if country.headline}<p class="eyebrow">{country.name}</p>{/if}
	<h1>{country.headline || country.name}</h1>
	{#if country.summary}<p class="lead">{country.summary}</p>{/if}
{/snippet}

{#if lead}
	<PhotoHero
		src="{folder}/{lead.file}"
		width={lead.width}
		height={lead.height}
		alt={lead.alt}
		children={words}
	>
		{#snippet credit()}{lead.caption}<br /><PhotoCredit photo={lead} />{/snippet}
	</PhotoHero>
{:else}
	<section class="band"><div class="plain col">{@render words()}</div></section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head"><h2>{m.numbers()}</h2></div>
		<div class="numbers">
			{#if share && muslims}
				<div class="card people">
					<HundredPeople name={country.name} christian={share.value} muslim={muslims.value} />
				</div>
			{/if}
			{@render tiles(numbers)}
		</div>
		{#if life.length}
			<h3 class="life">{m.life_in({ name: country.name })}</h3>
			{@render tiles(life)}
		{/if}
	</div>
</section>

{#if gallery.length}
	<section class="section">
		<div class="col">
			<div class="section-head"><h2>{m.gallery()}</h2></div>
			<Gallery photos={gallery} {folder} label={m.gallery()} />
		</div>
	</section>
{/if}

{#if country.stories.length}
	<section class="section band">
		<div class="col">
			<div class="section-head"><h2>{m.news()}</h2></div>
			<ul class="news">
				{#each country.stories as story (story.key)}
					<li class="card" id="news-{story.key}">
						<time class="eyebrow" datetime={story.date}>{shortDate(story.date)}</time>
						<h3>{story.headline}</h3>
						<p>{story.summary}</p>
						<p class="small muted">
							{m.read_more()}
							{#each story.links as link, i (link.url)}{i ? ', ' : ''}<a
									class="source"
									href={link.url}
								>
									{link.publisher}
								</a>{/each}
						</p>
					</li>
				{/each}
			</ul>
		</div>
	</section>
{/if}

{#if country.prayers.length}
	<section class={['section', { band: !country.stories.length }]}>
		<div class="col">
			<div class="section-head"><h2>{m.pray()}</h2></div>
			<PrayerWeek prayers={country.prayers} today={weekday.current} linkable />
		</div>
	</section>
{/if}

{#if country.history.length}
	<section class="section">
		<div class="col">
			<div class="section-head"><h2>{m.history()}</h2></div>
			<ol class="time">
				{#each country.history as line, i (line.text)}
					<li id="history-{i}">
						<b>{line.label}</b>
						<p>
							{line.text} <a class="source" href={line.source.url}>{line.source.publisher}</a>
						</p>
					</li>
				{/each}
			</ol>
		</div>
	</section>
{/if}

{#if country.facts.length}
	<section class="section band">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.facts()}</h2>
					<p class="muted">{m.facts_intro()}</p>
				</div>
			</div>
			<ul class="facts">
				{#each country.facts as fact, i (fact.text)}
					<li class="card" id="fact-{i}">
						<p>{fact.text}</p>
						<a class="source" href={fact.source.url}>
							{fact.source.publisher}, {fact.source.title}
						</a>
						<button class="btn btn-primary" onclick={() => copy(fact)}>
							{copied === fact.text ? m.copied() : m.copy()}
						</button>
					</li>
				{/each}
			</ul>
			<p role="status">{blocked ? m.copy_blocked() : ''}</p>
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head">
			<h2>{m.compare()}</h2>
			<a href={localizeHref('/compare')}>{m.see_compare()}</a>
		</div>
		<Compare countries={data.countries} current={country.slug} />
	</div>
</section>

<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.sources()}</h2>
				<p class="small muted">{m.sources_note()}</p>
			</div>
		</div>
		<ul class="sources">
			{#each sources as source (source.key)}
				<li><a class="source" href={source.url}>{source.publisher}, {source.title}</a></li>
			{/each}
		</ul>
	</div>
</section>

<style>
	.plain {
		padding-block: 3.5rem;
	}
	.plain .eyebrow {
		margin-block-end: 0.6rem;
		color: var(--accent);
	}
	.plain .lead {
		margin-block-start: 1rem;
		font-size: 1.125rem;
	}
	.numbers {
		display: grid;
		gap: 0.9rem;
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
		gap: 0.9rem;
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
		background: var(--ground);
		text-align: center;
		line-height: 1.4;
	}
	.tiles b {
		color: var(--ink);
		font: 600 2.25rem / 1.1 var(--font-display);
		letter-spacing: -0.02em;
	}
	/* The soft grounds need the full text colour to stay readable. */
	.tiles .source {
		margin-block-start: auto;
		padding-block-start: 0.35rem;
		color: var(--text);
	}
	.news {
		display: grid;
		gap: 1rem;
	}
	.news li {
		display: grid;
		gap: 0.4rem;
		padding: 1.25rem;
	}
	time {
		color: var(--hue-oxblood);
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
	.facts {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.facts li {
		display: flex;
		flex-direction: column;
		align-items: start;
		gap: 0.75rem;
		padding: 1.25rem;
	}
	.facts p {
		font: 500 1.125rem / 1.45 var(--font-display);
	}
	.facts button {
		margin-block-start: auto;
	}
	.sources li {
		padding-block: 0.4rem;
		overflow-wrap: anywhere;
	}
	/* The line a search result or a shared link points at. */
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>

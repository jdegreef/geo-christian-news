<script lang="ts">
	import ChildrensCards from '#lib/ChildrensCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import Quiz from '#lib/Quiz.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { figure, type Source } from '#lib/types.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const name = $derived(country.name);
	const inSentence = $derived(country.in_sentence);
	const map = $derived(data.map);

	const people = $derived(figure(country.figures, 'population'));
	const share = $derived(figure(country.figures, 'child_share'));
	const children = $derived(share && Math.round(share.value / 10));
	const words = $derived(
		new Intl.NumberFormat(getLocale(), {
			notation: 'compact',
			compactDisplay: 'long',
			maximumFractionDigits: 0
		})
	);

	const topics = {
		place: { text: m.children_place, hue: 'slate' },
		nature: { text: m.children_nature, hue: 'cypress' },
		people: { text: m.children_people_topic, hue: 'ochre' },
		church: { text: m.children_church, hue: 'indigo' },
		bible: { text: m.children_bible, hue: 'plum' },
		person: { text: m.children_person, hue: 'oxblood' }
	};
	const regions = {
		africa: m.map_africa,
		asia: m.map_asia,
		europe: m.map_europe,
		'north-america': m.map_north_america,
		'south-america': m.map_south_america,
		oceania: m.map_oceania
	};

	// Only the questions: the facts, with their photos and sources, are already on the page.
	const questions = $derived(
		country.facts.map(({ question, answers, answer }) => ({ question, answers, answer }))
	);

	const sources = $derived([
		...new Map<string, Source>(
			[
				country.capital_source,
				...country.figures.map((f) => f.source),
				...country.facts.map((f) => f.source)
			].map((source) => [source.key, source])
		).values()
	]);
</script>

{#snippet title()}
	<p class="eyebrow">{m.children_eyebrow()}</p>
	<h1>{m.children_hello({ name: inSentence })}</h1>
{/snippet}

<PageHead
	title={m.children_link({ name })}
	description={m.children_description({ name })}
	listed={country.finished}
	photo={country.photo}
/>

<div class="childrens-page">
	<p class="print-title">{m.children_hello({ name: inSentence })}</p>
	{#if country.photo}
		<PhotoHero photos={[country.photo]} folder="{PHOTOS}/{country.slug}" children={title} />
	{:else}
		<section class="section band"><div class="col">{@render title()}</div></section>
	{/if}

	<section class="section">
		<div class="col">
			<div class="section-head"><h2>{m.children_where({ name: inSentence })}</h2></div>
			<div class="where">
				{#if map}
					<svg
						class="map"
						viewBox={map.view.join(' ')}
						role="img"
						aria-label={m.children_map({ place: regions[map.region](), name: inSentence })}
					>
						<path class="others" d={map.others} />
						<path class="here" d={map.country} />
					</svg>
				{/if}
				<dl>
					<div>
						<dt>{m.children_capital()}</dt>
						<dd>{country.capital}</dd>
					</div>
					{#if people}
						<div>
							<dt>{m.children_people()}</dt>
							<dd>{m.children_people_about({ n: words.format(people.value) })}</dd>
						</div>
					{/if}
					{#if children}
						<div>
							<dt>{m.children_ten({ n: String(children) })}</dt>
							<dd class="ten" aria-hidden="true">
								{#each { length: 10 }, i (i)}
									<svg class={{ child: i < children }} viewBox="0 0 20 44">
										<circle cx="10" cy="7" r="6" />
										<path d="M2 22a8 8 0 0 1 16 0v10h-3v11H5V32H2z" />
									</svg>
								{/each}
							</dd>
						</div>
					{/if}
				</dl>
			</div>
		</div>
	</section>

	<section class="section band">
		<div class="col">
			<div class="section-head"><h2>{m.children_facts()}</h2></div>
			<ul class="facts">
				{#each country.facts as fact (fact.title)}
					<li class="card">
						{#if fact.photo}
							<figure>
								<img
									src="{PHOTOS}/{country.slug}/{fact.photo.file}-800.webp"
									width={fact.photo.width}
									height={fact.photo.height}
									alt={fact.photo.alt}
									style:object-position={fact.photo.focus}
									loading="lazy"
								/>
								<figcaption class="muted">
									{fact.photo.caption}. <PhotoCredit photo={fact.photo} />
								</figcaption>
							</figure>
						{/if}
						<p
							class="topic"
							style:--ink="var(--hue-{topics[fact.topic].hue})"
							style:--ground="var(--hue-{topics[fact.topic].hue}-soft)"
						>
							{topics[fact.topic].text()}
						</p>
						<h3>{fact.title}</h3>
						<p>{fact.text}</p>
					</li>
				{/each}
			</ul>
		</div>
	</section>

	<section class="section">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.children_quiz()}</h2>
					<p class="muted">{m.children_quiz_note()}</p>
				</div>
			</div>
			{#key country.slug}<Quiz {questions} />{/key}
		</div>
	</section>

	<section class="section band">
		<div class="col pray">
			<div>
				<h2>{m.children_pray({ name: inSentence })}</h2>
				<p class="prayer">{country.prayer}</p>
			</div>
			{#if country.talk.length}
				<div>
					<h2>{m.children_talk()}</h2>
					<ul class="talk">
						{#each country.talk as question (question)}<li>{question}</li>{/each}
					</ul>
				</div>
			{/if}
		</div>
	</section>

	{#if map}
		<section class="section colour">
			<div class="col">
				<div class="section-head">
					<div>
						<h2>{m.children_colour({ name: inSentence })}</h2>
						<p class="muted note">{m.children_colour_note()}</p>
					</div>
					<div class="links">
						<a href={localizeHref('/learn#family')}>{m.learn_family_link()}</a>
						<button class="btn" onclick={() => print()}>{m.children_print()}</button>
					</div>
				</div>
				<svg
					class="outline"
					viewBox={map.box.join(' ')}
					role="img"
					aria-label={m.children_outline({ name: inSentence })}
				>
					<path d={map.country} />
				</svg>
			</div>
		</section>
	{/if}

	{#if data.others.length}
		<section class="section band others-list">
			<div class="col">
				<div class="section-head">
					<h2>{m.children_more()}</h2>
					<a href={localizeHref(`/countries/${country.slug}`)}>
						{m.history_back({ name: inSentence })}
					</a>
				</div>
				<ChildrensCards countries={data.others} />
			</div>
		</section>
	{/if}

	<section class="section">
		<div class="col">
			<details>
				<summary>{m.children_grown_ups()}</summary>
				<ul class="sources">
					{#each country.facts as fact (fact.title)}
						<li>
							{fact.title}:
							<a class="source" href={fact.source.url}>
								{fact.source.publisher}, {fact.source.title}
							</a>
						</li>
					{/each}
					{#each sources.filter((s) => !country.facts.some((f) => f.source.key === s.key)) as source (source.key)}
						<li>
							<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
						</li>
					{/each}
				</ul>
			</details>
		</div>
	</section>
</div>

<style>
	/* Larger than the rest of the site: many readers here are new to reading. */
	.childrens-page {
		font-size: 1.125rem;
	}
	h2 {
		font-size: clamp(1.625rem, 4vw, 2.125rem);
	}
	.where {
		display: grid;
		gap: 2rem;
		align-items: center;
	}
	@media (min-width: 768px) {
		.where,
		.pray {
			grid-template-columns: 1fr 1fr;
			gap: 4rem;
		}
	}
	.map {
		display: block;
		width: 100%;
		max-height: 30rem;
	}
	path {
		vector-effect: non-scaling-stroke;
		stroke-linejoin: round;
	}
	.others {
		fill: var(--border);
		stroke: var(--bg);
	}
	.here {
		fill: var(--bar-strong);
		stroke: var(--bg);
	}
	dl {
		display: grid;
		gap: 1.5rem;
		margin: 0;
	}
	dt {
		color: var(--muted);
	}
	dd {
		margin: 0;
		font: 600 clamp(1.75rem, 4vw, 2.25rem) / 1.25 var(--font-display);
	}
	.ten {
		display: flex;
		gap: 0.4rem;
		max-width: 22rem;
		margin-block-start: 0.6rem;
	}
	.ten svg {
		flex: 1;
		fill: var(--border);
	}
	.ten .child {
		fill: var(--bar-strong);
	}
	.facts {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(21rem, 100%), 1fr));
		gap: 1.25rem;
	}
	.facts li {
		padding: 1.25rem;
		overflow: hidden;
		break-inside: avoid;
	}
	figure {
		margin: -1.25rem -1.25rem 1rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 10;
		object-fit: cover;
	}
	figcaption {
		padding: 0.5rem 1.25rem 0;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
	.topic {
		display: inline-block;
		margin-block-end: 0.6rem;
		padding: 0.15rem 0.7rem;
		border-radius: var(--radius-pill);
		background: var(--ground);
		color: var(--ink);
		font-size: var(--fs-small);
		font-weight: 600;
	}
	.facts h3 {
		margin-block-end: 0.4rem;
	}
	.pray {
		display: grid;
		gap: 3rem;
	}
	.prayer {
		margin-block-start: 1rem;
		font: 400 clamp(1.375rem, 2.6vw, 1.625rem) / 1.5 var(--font-display);
	}
	.talk {
		display: grid;
		gap: 1rem;
		margin-block-start: 1rem;
	}
	.talk li {
		padding-inline-start: 1rem;
		border-inline-start: 2px solid var(--gold);
	}
	.links {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem 1.25rem;
	}
	.outline {
		display: block;
		width: 100%;
		max-height: 26rem;
	}
	.outline path {
		fill: var(--surface);
		stroke: var(--text);
		stroke-width: 2.5px;
	}
	summary {
		padding-block: 0.6rem;
		font-weight: 600;
		cursor: pointer;
	}
	.sources li {
		padding-block: 0.4rem;
		font-size: var(--fs-small);
		overflow-wrap: anywhere;
	}
	.print-title {
		display: none;
	}
	@media print {
		.print-title {
			display: block;
			padding-inline: 1.25rem;
			font: 600 2.25rem / 1.2 var(--font-display);
		}
		:global(body:has(.childrens-page) .skip),
		/* The photo at the top: its words are white, and paper has no photo behind them. */
		.print-title + :global(section),
		:global(body:has(.childrens-page)) > :global(div > :is(nav, footer)),
		.others-list,
		.note,
		.links {
			display: none;
		}
		.section {
			padding-block: 1rem;
		}
		.section-head {
			break-after: avoid;
		}
		.where,
		.pray {
			break-inside: avoid;
		}
		.colour {
			break-before: page;
		}
		.outline {
			max-height: 85vh;
		}
	}
</style>

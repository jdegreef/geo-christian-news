<script lang="ts">
	import HundredPeople from '#lib/HundredPeople.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { hundred, keyNumbers } from '#lib/slides/pack.ts';
	import { sourcesOf } from '#lib/types.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const photo = $derived(country.photos.at(0));
	const title = $derived(m.pack_church_in({ name: country.name }));
	const people = $derived(hundred(country));
	const numbers = $derived(keyNumbers(country.figures));
	const facts = $derived(country.moments.map((moment) => moment.fact));

	// Paper has no links, so each line carries the number of its source in the list at the end.
	const sources = $derived(sourcesOf(numbers, people ?? [], facts, country.history));
	const ref = (key: string) => sources.findIndex((s) => s.key === key) + 1;
</script>

<PageHead {title} listed={false} />
<Sheet
	back="/countries/{country.slug}/pack"
	label={m.pack_title({ name: country.name })}
	more="/countries/{country.slug}"
>
	{#if photo}
		<img
			src="/photos/{country.slug}/{photo.file}-1600.webp"
			alt={photo.alt}
			width={photo.width}
			height={photo.height}
			style:object-position={photo.focus}
		/>
		<p class="credit">{photo.caption}. <PhotoCredit {photo} /></p>
	{/if}
	<h1>{title}</h1>
	<!-- The summary carries on from the headline. -->
	{#if country.headline || country.summary}
		<p class="summary">
			{#if country.headline}<b>{country.headline}.</b>{/if}
			{country.summary}
		</p>
	{/if}

	<ul class="numbers">
		{#each numbers as n (n.label)}
			<li><b>{n.value}</b> {n.label} <sup>{ref(n.source.key)}</sup></li>
		{/each}
	</ul>

	<div class="two">
		{#if people}
			{const [share, muslims] = $derived(people)}
			<div class="people">
				<HundredPeople name={country.name} christian={share.value} muslim={muslims.value} />
				<p class="credit">
					{m.sources()}: {[...new Set(people.map((f) => ref(f.source.key)))].join(', ')}
				</p>
			</div>
		{/if}
		{#if facts.length}
			<section>
				<h2>{m.pack_facts()}</h2>
				<ul class="facts">
					{#each facts as fact (fact.text)}
						<li>{fact.text} <sup>{ref(fact.source.key)}</sup></li>
					{/each}
				</ul>
			</section>
		{/if}
	</div>

	{#if country.history.length}
		<section class="story">
			<h2>{m.history()}</h2>
			<ol>
				{#each country.history as line (line.text)}
					<li><b>{line.label}</b><span>{line.text} <sup>{ref(line.source.key)}</sup></span></li>
				{/each}
			</ol>
		</section>
	{/if}

	<section class="sources">
		<h2>{m.sources()}</h2>
		<ol>
			{#each sources as source (source.key)}
				<li><a href={source.url}>{source.publisher}, {source.title}</a></li>
			{/each}
		</ol>
		<p>{m.sources_note()}</p>
	</section>
</Sheet>

<style>
	img {
		display: block;
		width: 100%;
		height: 13rem;
		object-fit: cover;
		border-radius: var(--radius-sm);
	}
	.credit {
		max-width: none;
		margin-block: 0.4rem 1.25rem;
		color: var(--muted);
		font-size: var(--fs-eyebrow);
	}
	.summary {
		max-width: none;
		margin-block-start: 0.6rem;
		font-size: 1.0625rem;
	}
	.numbers {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(8rem, 1fr));
		gap: 0.75rem;
		margin-block: 1.25rem;
	}
	.numbers li {
		padding: 0.8rem;
		border-radius: var(--radius-sm);
		background: var(--accent-soft);
		font-size: var(--fs-small);
		line-height: 1.4;
	}
	.numbers b {
		display: block;
		color: var(--accent);
		font: 600 1.75rem / 1.2 var(--font-display);
	}
	.two {
		display: grid;
		gap: 1.75rem;
	}
	.people {
		max-width: 16rem;
	}
	h2 {
		margin-block-end: 0.5rem;
		font-size: var(--fs-h3);
	}
	.facts li {
		padding-block: 0.55rem;
		border-block-start: 1px solid var(--border);
	}
	.story {
		margin-block-start: 1.75rem;
	}
	.story li {
		display: grid;
		grid-template-columns: 5.5rem minmax(0, 1fr);
		gap: 0.75rem;
		padding-block: 0.4rem;
		border-block-start: 1px solid var(--border);
	}
	.story b {
		color: var(--hue-ochre);
	}
	sup {
		color: var(--muted);
		font-size: 0.8125rem;
		line-height: 0;
	}
	.sources {
		margin-block-start: 1.5rem;
		font-size: var(--fs-eyebrow);
	}
	.sources ol {
		padding-inline-start: 1.6rem;
		list-style: decimal;
	}
	.sources li {
		padding-block: 0.25rem;
	}
	.sources a {
		color: inherit;
	}
	.sources p {
		max-width: none;
		margin-block-start: 0.5rem;
		color: var(--muted);
	}
	@media (min-width: 40em) {
		.two:has(.people) {
			grid-template-columns: minmax(0, 15rem) minmax(0, 1fr);
		}
	}
	/* Smaller on paper, so that it all fits on two sides. */
	@media print {
		.credit,
		.sources {
			font-size: 0.75rem;
		}
		sup {
			font-size: 0.7em;
		}
		.sources li {
			padding-block: 0.1rem;
		}
		img {
			height: 76mm;
		}
		.two:has(.people) {
			grid-template-columns: 58mm minmax(0, 1fr);
		}
		/* The second side: turn over for the story. */
		.story {
			break-before: page;
			margin-block-start: 0;
		}
		.story li {
			padding-block: 0.28rem;
		}
		.sources ol {
			columns: 2;
			column-gap: 2rem;
		}
	}
</style>

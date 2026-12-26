<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { Source } from '#lib/types.ts';

	let { data } = $props();
	const history = $derived(data.history);
	const title = $derived(m.history_title({ name: history.name }));

	// Numbered in the order a reader meets them, so the same source keeps one number throughout.
	const references = $derived([
		...new Map(
			[
				...history.chapters.flatMap((c) => c.passages.flatMap((p) => p.sources)),
				...history.timeline.map((line) => line.source),
				...history.people.map((person) => person.source)
			].map((source) => [source.key, source])
		).values()
	]);
	const place = $derived(new Map(references.map((source, i) => [source.key, i + 1])));
</script>

{#snippet cite(sources: Source[])}
	<sup>
		{#each sources as source (source.key)}
			<a
				href="#ref-{place.get(source.key)}"
				title="{source.publisher}, {source.title}"
				aria-label={m.history_reference({
					n: String(place.get(source.key)),
					publisher: source.publisher,
					title: source.title
				})}
			>
				{place.get(source.key)}
			</a>
		{/each}
	</sup>
{/snippet}

{#snippet words()}
	<p class="eyebrow">{m.history_eyebrow()}</p>
	<h1>{history.name}</h1>
	<p class="lead">{history.summary}</p>
{/snippet}

<PageHead {title} description={history.summary} listed={history.finished} />

{#if history.photos.length}
	<PhotoHero photos={history.photos} folder="/photos/{history.slug}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

<div class="section col layout">
	<nav aria-label={m.history_contents()}>
		<h2 class="eyebrow">{m.history_contents()}</h2>
		<ol>
			{#each history.chapters as chapter, i (i)}
				<li><a href="#chapter-{i}">{chapter.title}</a></li>
			{/each}
			{#if history.timeline.length}<li><a href="#timeline">{m.history_timeline()}</a></li>{/if}
			{#if history.people.length}<li><a href="#people">{m.history_people()}</a></li>{/if}
			<li><a href="#references">{m.history_references()}</a></li>
		</ol>
	</nav>

	<article>
		{#each history.chapters as chapter, i (i)}
			<section id="chapter-{i}">
				<p class="eyebrow period">{chapter.period}</p>
				<h2>{chapter.title}</h2>
				{#each chapter.passages as passage (passage.text)}
					<p>{passage.text}{@render cite(passage.sources)}</p>
				{/each}
			</section>
		{/each}

		{#if history.timeline.length}
			<section id="timeline">
				<h2>{m.history_timeline()}</h2>
				<ol class="time">
					{#each history.timeline as line (line.text)}
						<li>
							<b>{line.label}</b>
							<p>{line.text}{@render cite([line.source])}</p>
						</li>
					{/each}
				</ol>
			</section>
		{/if}

		{#if history.people.length}
			<section id="people">
				<h2>{m.history_people()}</h2>
				<ul class="people">
					{#each history.people as person, i (person.name)}
						<li class="card" id="person-{i}">
							<h3>{person.name}</h3>
							{#if person.years}<p class="small muted">{person.years}</p>{/if}
							<p>{person.text}{@render cite([person.source])}</p>
						</li>
					{/each}
				</ul>
			</section>
		{/if}

		<section id="references">
			<h2>{m.history_references()}</h2>
			<p class="small muted">{m.history_references_note()}</p>
			<ol class="references">
				{#each references as source, i (source.key)}
					<li id="ref-{i + 1}">
						<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
					</li>
				{/each}
			</ol>
		</section>
		<p>
			<a href={localizeHref(`/countries/${history.slug}`)}>
				{m.history_back({ name: history.name })}
			</a>
		</p>
	</article>
</div>

<style>
	.layout {
		display: grid;
		gap: 2.5rem;
	}
	nav ol {
		margin-block-start: 0.6rem;
	}
	nav li a {
		display: block;
		padding-block: 0.4rem;
		font-size: var(--fs-small);
		line-height: 1.4;
	}
	nav h2 {
		color: var(--muted);
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 14rem minmax(0, 44rem);
			gap: 4rem;
		}
		nav {
			position: sticky;
			inset-block-start: 5.5rem;
			align-self: start;
		}
	}
	article {
		display: grid;
		gap: 3rem;
	}
	article section > p:not(.eyebrow, .small) {
		margin-block-start: 1rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.period {
		margin-block-end: 0.4rem;
		color: var(--hue-ochre);
	}
	sup {
		margin-inline-start: 0.15em;
		font-size: 0.7em;
		line-height: 0;
		white-space: nowrap;
	}
	sup a {
		padding: 0.3em 0.2em;
	}
	.time {
		margin-block-start: 1rem;
	}
	.time li {
		display: grid;
		grid-template-columns: 5.5rem minmax(0, 1fr);
		gap: 1rem;
		align-items: baseline;
		padding-block: 0.8rem;
		border-block-start: 1px solid var(--border);
	}
	.time b {
		color: var(--hue-ochre);
		font: 600 var(--fs-h3) / 1.2 var(--font-display);
	}
	.people {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(18rem, 100%), 1fr));
		gap: 1rem;
		margin-block-start: 1rem;
	}
	.people li {
		padding: 1.25rem;
	}
	.people h3 + p {
		margin-block-end: 0.5rem;
	}
	.references {
		margin-block-start: 1rem;
		padding-inline-start: 1.75rem;
		list-style: decimal;
	}
	.references li {
		padding-block: 0.3rem;
		font-size: var(--fs-small);
		overflow-wrap: anywhere;
	}
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>

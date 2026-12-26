<script lang="ts">
	import { onMount } from 'svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import WhereNext from '#lib/WhereNext.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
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

	/** The part in view, to mark on the list beside the text. */
	let reading = $state('');
	let article: HTMLElement;
	onMount(() => {
		const watcher = new IntersectionObserver(
			(parts) => {
				for (const part of parts) if (part.isIntersecting) reading = part.target.id;
			},
			// A thin line, a third of the way down the screen.
			{ rootMargin: '-33% 0px -66% 0px' }
		);
		for (const part of article.querySelectorAll('section[id]')) watcher.observe(part);
		return () => watcher.disconnect();
	});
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

{#snippet jump(id: string, text: string)}
	<li><a href="#{id}" aria-current={reading === id ? 'location' : undefined}>{text}</a></li>
{/snippet}

{#snippet words()}
	<p class="eyebrow">{m.history_eyebrow()}</p>
	<h1>{history.name}</h1>
	<p class="lead">{history.summary}</p>
{/snippet}

<PageHead {title} description={history.summary} listed={history.finished} />

{#if history.photos.length}
	<PhotoHero photos={history.photos} folder="{PHOTOS}/{history.slug}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

<div class="section col layout">
	<nav aria-label={m.history_contents()}>
		<h2 class="eyebrow">{m.history_contents()}</h2>
		<ol>
			{#each history.chapters as chapter, i (i)}
				{@render jump(`chapter-${i}`, chapter.title)}
			{/each}
			{#if history.timeline.length}{@render jump('timeline', m.history_timeline())}{/if}
			{#if history.people.length}{@render jump('people', m.history_people())}{/if}
			{@render jump('references', m.history_references())}
		</ol>
	</nav>

	<article bind:this={article}>
		{#each history.chapters as chapter, i (i)}
			<section id="chapter-{i}" class="chapter">
				<p class="period">{chapter.period}</p>
				<h2>{chapter.title}</h2>
				{#if chapter.photo}
					{const photo = $derived(chapter.photo)}
					<figure>
						<img
							src="{PHOTOS}/{history.slug}/{photo.file}-800.webp"
							srcset="{PHOTOS}/{history.slug}/{photo.file}-800.webp 800w, {PHOTOS}/{history.slug}/{photo.file}-1600.webp 1600w"
							sizes="(min-width: 900px) 44rem, 90vw"
							width={photo.width}
							height={photo.height}
							alt={photo.alt}
							style:object-position={photo.focus}
							loading="lazy"
						/>
						<figcaption>
							{photo.caption}
							<small class="muted"><PhotoCredit {photo} /></small>
						</figcaption>
					</figure>
				{/if}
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

<WhereNext {...data.where} page="/history" />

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
	nav a[aria-current] {
		color: var(--text);
		font-weight: 600;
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
	article > :not(.chapter) + :not(.chapter) {
		margin-block-start: 3.5rem;
	}
	/* One line runs down the story, with a mark where each part of it begins. */
	.chapter {
		position: relative;
		padding-inline-start: clamp(1.5rem, 4vw, 3rem);
		padding-block-end: clamp(3.5rem, 7vw, 5.5rem);
		border-inline-start: 1px solid var(--gold);
	}
	.chapter::before {
		content: '';
		position: absolute;
		inset-block-start: 0.55rem;
		inset-inline-start: -6px;
		width: 11px;
		height: 11px;
		border: 2px solid var(--gold);
		border-radius: 50%;
		background: var(--bg);
	}
	.chapter + :not(.chapter) {
		margin-block-start: 3.5rem;
	}
	figure {
		margin-block: 1.5rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 10;
		object-fit: cover;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	figcaption {
		padding-block-start: 0.6rem;
		font-size: var(--fs-small);
		line-height: 1.45;
	}
	figcaption small {
		display: block;
		font-size: var(--fs-eyebrow);
	}
	article section > p:not(.period, .small) {
		margin-block-start: 1rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.period {
		margin-block-end: 0.35rem;
		color: var(--hue-ochre);
		font: 600 clamp(1.5rem, 3.4vw, 2.125rem) / 1.2 var(--font-display);
	}
	sup {
		margin-inline-start: 0.15em;
		font-size: 0.75em;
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

<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import Contents from '#lib/Contents.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import References from '#lib/References.svelte';
	import WhereNext from '#lib/WhereNext.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const history = $derived(data.history);
	const title = $derived(m.history_title({ name: history.name }));

	const references = $derived(
		numbered([
			...history.chapters.flatMap((c) => c.passages.flatMap((p) => p.sources)),
			...history.timeline.map((line) => line.source),
			...history.people.map((person) => person.source)
		])
	);
	const parts = $derived([
		...history.chapters.map((chapter, i) => ({ id: `chapter-${i}`, title: chapter.title })),
		...(history.timeline.length ? [{ id: 'timeline', title: m.history_timeline() }] : []),
		...(history.people.length ? [{ id: 'people', title: m.history_people() }] : []),
		{ id: 'references', title: m.history_references() }
	]);
</script>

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
	<Contents {parts} />

	<article>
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
				{#each chapter.passages as passage (passage)}
					<p><Linked words={passage.text} /><Cite sources={passage.sources} {references} /></p>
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
							<p>{line.text}<Cite sources={[line.source]} {references} /></p>
						</li>
					{/each}
				</ol>
			</section>
		{/if}

		{#if history.people.length}
			<section id="people">
				<h2>{m.history_people()}</h2>
				<ul class="people">
					{#each history.people as person, i (i)}
						<li class="card" id="person-{i}">
							<h3><Linked words={person.name} /></h3>
							{#if person.years}<p class="small muted">{person.years}</p>{/if}
							<p><Linked words={person.text} /><Cite sources={[person.source]} {references} /></p>
						</li>
					{/each}
				</ul>
			</section>
		{/if}

		<References {references} />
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
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 14rem minmax(0, 44rem);
			gap: 4rem;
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
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>

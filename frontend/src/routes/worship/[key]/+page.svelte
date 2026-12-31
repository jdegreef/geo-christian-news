<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import JumpNav from '#lib/JumpNav.svelte';
	import Linked from '#lib/Linked.svelte';
	import LordsPrayers from '#lib/LordsPrayers.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import References from '#lib/References.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const page = $derived(data.page);
	const groups = $derived([...new Set(page.entries.map((e) => e.group))]);
	const references = $derived(
		numbered([
			...page.entries.flatMap((e) => [
				...(e.words ? [e.words.source] : []),
				...e.passages.flatMap((p) => p.sources)
			]),
			...page.prayers.map((p) => p.source)
		])
	);
</script>

{#snippet words()}
	<p class="eyebrow">{m.worship_title()}</p>
	<h1>{page.title}</h1>
	<p class="lead">{page.summary}</p>
{/snippet}

<PageHead title={page.title} description={page.summary} listed={page.finished} photo={page.photo} />

{#if page.photo}
	<PhotoHero photos={[page.photo]} folder="{PHOTOS}/{page.photo.folder}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

{#if groups.length > 1}
	<JumpNav
		items={[
			...groups.map((text, i) => ({ id: `group-${i}`, text })),
			{ id: 'references', text: m.history_references() }
		]}
	/>
{/if}

{#if page.prayers.length}
	<section class="section">
		<div class="col"><LordsPrayers prayers={page.prayers} {references} /></div>
	</section>
{/if}

{#each groups as group, i (group)}
	<section class={['section', { band: i % 2 }]} id="group-{i}">
		<div class="col">
			<h2 class="group">{group}</h2>
			{#each page.entries.filter((e) => e.group === group) as entry (entry.key)}
				<article id={entry.key} class={{ pictured: entry.photo }}>
					<div class="text">
						<header>
							<h3>{entry.title}</h3>
							<p class="small muted">{[entry.place, entry.when].filter(Boolean).join(' · ')}</p>
						</header>
						{#each entry.passages as passage (passage)}
							<p><Linked words={passage.text} /><Cite sources={passage.sources} {references} /></p>
						{/each}
						{#if entry.words}
							<figure class="card song">
								<blockquote lang={entry.words.language} dir="auto">{entry.words.text}</blockquote>
								{#if entry.words.english}
									<div>
										<p class="eyebrow">{m.worship_meaning()}</p>
										<blockquote>{entry.words.english}</blockquote>
									</div>
								{/if}
								<figcaption class="small muted">
									{entry.words.note}<Cite sources={[entry.words.source]} {references} />
								</figcaption>
							</figure>
						{/if}
						{#if entry.countries.length}
							<ul>
								{#each entry.countries as { slug, name } (slug)}
									<li><a class="btn" href={localizeHref(`/countries/${slug}`)}>{name}</a></li>
								{/each}
							</ul>
						{/if}
					</div>
					{#if entry.photo}
						{const photo = $derived(entry.photo)}
						<figure class="photo">
							<img
								src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
								width={photo.width}
								height={photo.height}
								alt={photo.alt}
								loading="lazy"
							/>
							<figcaption class="muted">{photo.caption}. <PhotoCredit {photo} /></figcaption>
						</figure>
					{/if}
				</article>
			{/each}
		</div>
	</section>
{/each}

<div class="section col"><References {references} /></div>

<section class="section band">
	<div class="col">
		<div class="section-head"><h2>{m.worship_all()}</h2></div>
		<PictureCards guides={data.others} under="/worship" />
	</div>
</section>

<style>
	article {
		display: grid;
		gap: 1.5rem 3rem;
		padding-block: 2.25rem;
		border-block-start: 1px solid var(--border);
	}
	.group {
		margin-block-end: 1.5rem;
	}
	.text p:not(.small, .eyebrow) {
		margin-block-start: 0.9rem;
		line-height: 1.75;
	}
	.song {
		display: grid;
		gap: 1rem 2rem;
		margin-block-start: 1.5rem;
		padding: 1.25rem 1.5rem;
	}
	blockquote {
		margin: 0;
		font: 500 1.0625rem / 1.7 var(--font-display);
		white-space: pre-line;
	}
	.song figcaption {
		grid-column: 1 / -1;
	}
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
		margin-block-start: 1.25rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		max-height: 34rem;
		object-fit: contain;
		object-position: 0 0;
		border-radius: var(--radius-card);
	}
	.photo figcaption {
		padding-block-start: 0.5rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
	@media (min-width: 560px) {
		.song:has(div) {
			grid-template-columns: 1fr 1fr;
		}
	}
	@media (min-width: 900px) {
		.pictured {
			grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
		}
		/* With no photo beside it, the title takes the start of the row. */
		article:not(.pictured) .text {
			display: grid;
			grid-template-columns: minmax(0, 1fr) minmax(0, 1.9fr);
			column-gap: 3rem;
			& > * {
				grid-column: 2;
			}
			& > header {
				grid-area: 1 / 1 / span 12;
			}
			& > header + p {
				margin-block-start: 0;
			}
		}
	}
</style>

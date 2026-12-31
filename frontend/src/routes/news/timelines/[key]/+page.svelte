<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import References from '#lib/References.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { shortDate } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';
	import { placeName } from '#lib/types.ts';

	let { data } = $props();
	const timeline = $derived(data.timeline);
	const references = $derived(numbered(timeline.events.flatMap((event) => event.sources)));
</script>

{#snippet words()}
	<p class="eyebrow">{m.timelines_eyebrow()}</p>
	<h1>{timeline.title}</h1>
	<p class="lead">{timeline.summary}</p>
{/snippet}

<PageHead
	title={timeline.title}
	description={timeline.summary}
	listed={timeline.finished}
	photo={timeline.photo}
/>

{#if timeline.photo}
	<PhotoHero photos={[timeline.photo]} folder="{PHOTOS}/{timeline.photo.folder}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

<div class="section col">
	<ol>
		{#each timeline.events as { when, text, sources, story }, i (i)}
			<li class={{ ours: story }}>
				<p class="when">{story ? shortDate(story.date) : when}</p>
				{#if story}
					<div>
						<p class="eyebrow">{m.timelines_story()}</p>
						<h2><a href={localizeHref(`/news/${story.key}`)}>{story.headline}</a></h2>
						<p>{story.summary}</p>
					</div>
				{:else}
					<p><Linked words={text} /><Cite {sources} {references} /></p>
				{/if}
			</li>
		{/each}
	</ol>
	<p class="places">
		{#each timeline.countries as place (place.slug)}
			<a class="btn" href={localizeHref(`/news?country=${place.slug}`)}>
				{m.news_country_link({ name: placeName(place, getLocale()) ?? place.iso2 })}
			</a>
		{/each}
	</p>
	<References {references} />
</div>

<section class="section band">
	<div class="col">
		<div class="section-head">
			<h2>{m.timelines_more()}</h2>
			<a href={localizeHref('/news/timelines')}>{m.timelines_all()}</a>
		</div>
		<PictureCards guides={data.others} under="/news/timelines" />
	</div>
</section>

<style>
	ol {
		max-width: 52rem;
		border-inline-start: 2px solid var(--border-strong);
	}
	li {
		position: relative;
		display: grid;
		gap: 0.25rem 1.5rem;
		padding-block-end: 2rem;
		padding-inline-start: 1.75rem;
	}
	/* A mark on the line for each event, filled for one of our own reports. */
	li::before {
		content: '';
		position: absolute;
		inset-block-start: 0.35rem;
		inset-inline-start: calc(-0.4375rem - 1px);
		width: 0.875rem;
		height: 0.875rem;
		border: 2px solid var(--border-strong);
		border-radius: 50%;
		background: var(--bg);
	}
	.ours::before {
		border-color: var(--gold);
		background: var(--gold);
	}
	.when {
		color: var(--hue-ochre);
		font: 600 1.0625rem / 1.5 var(--font-display);
	}
	li p {
		font-size: 1.0625rem;
	}
	li .eyebrow {
		color: var(--muted);
		font-size: var(--fs-eyebrow);
	}
	li h2 {
		margin-block: 0.15rem 0.4rem;
		font-size: var(--fs-h3);
	}
	.places {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
		margin-block: 1rem 3.5rem;
	}
</style>

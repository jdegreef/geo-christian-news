<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import StoryPlaces from '#lib/StoryPlaces.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { Story } from '#lib/types.ts';

	/** A story in brief. All of it leads to the story's own page.
	 *
	 *  `size`: `lead` opens the news page, `row` is a small photo beside a headline.
	 *  `places`: name the countries. `heading`: the level that fits the page. */
	let {
		story,
		size = 'card',
		places = true,
		heading = 'h3'
	}: {
		story: Story;
		size?: 'lead' | 'card' | 'row';
		places?: boolean;
		heading?: 'h2' | 'h3';
	} = $props();
	const photo = $derived(story.photo);
</script>

<article class={[size, { card: size === 'card' }]}>
	{#if photo}
		<img
			src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
			srcset={size === 'lead'
				? `${PHOTOS}/${photo.folder}/${photo.file}-800.webp 800w, ${PHOTOS}/${photo.folder}/${photo.file}-1600.webp 1600w`
				: undefined}
			sizes={size === 'lead' ? '(min-width: 900px) 46rem, 100vw' : undefined}
			width={photo.width}
			height={photo.height}
			alt={photo.alt}
			style:object-position={photo.focus}
			loading={size === 'lead' ? 'eager' : 'lazy'}
		/>
	{/if}
	<div class="words">
		<StoryPlaces {story} {places} />
		<svelte:element this={heading} class="headline">
			<a href={localizeHref(`/news/${story.key}`)}>{story.headline}</a>
		</svelte:element>
		{#if size !== 'row'}<p class="summary">{story.summary}</p>{/if}
		{#if photo}<p class="credit muted"><PhotoCredit {photo} library /></p>{/if}
	</div>
</article>

<style>
	article {
		position: relative;
		display: flex;
		flex-direction: column;
		height: 100%;
	}
	.card {
		overflow: hidden;
		transition:
			border-color var(--duration-fast),
			box-shadow var(--duration-fast);
	}
	.card:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 3 / 2;
		object-fit: cover;
		background: var(--surface-2);
	}
	.words {
		display: flex;
		flex: 1;
		flex-direction: column;
		gap: 0.5rem;
	}
	.card .words {
		padding: 1.1rem 1.25rem 1rem;
	}
	.headline {
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	.headline a {
		color: var(--text);
	}
	/* The whole story is the link. */
	.headline a::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: var(--radius-card);
	}
	.headline a:focus-visible {
		outline: none;
	}
	.headline a:focus-visible::after {
		outline: 2px solid var(--accent);
		outline-offset: 2px;
	}
	.card .headline a:focus-visible::after {
		outline-offset: -2px;
	}
	/* The start of the story; the rest is on its page. */
	.card .summary {
		display: -webkit-box;
		overflow: hidden;
		-webkit-box-orient: vertical;
		-webkit-line-clamp: 4;
		line-clamp: 4;
	}
	/* Above the link that covers the story, so the credit's own links work. */
	.credit {
		position: relative;
		z-index: 1;
		align-self: start;
		margin-block-start: auto;
		padding-block-start: 0.3rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.5;
	}

	.lead img {
		aspect-ratio: 16 / 10;
		border-radius: var(--radius-card);
	}
	.lead .words {
		padding-block-start: 1.25rem;
	}
	.lead .headline {
		font-size: clamp(1.75rem, 3.6vw, 2.5rem);
		line-height: 1.15;
		letter-spacing: -0.018em;
	}
	.lead .summary {
		font-size: 1.125rem;
	}

	.row {
		flex-direction: row;
		gap: 1rem;
	}
	.row img {
		flex: none;
		align-self: start;
		width: clamp(6.5rem, 26vw, 8.5rem);
		aspect-ratio: 1;
		border-radius: var(--radius-sm);
	}
	.row .words {
		gap: 0.35rem;
	}
	.row .headline {
		font-size: 1.125rem;
	}
	.row .credit {
		margin-block-start: 0;
	}
</style>

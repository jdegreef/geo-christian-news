<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { TopicCard } from '#lib/types.ts';

	let { topics }: { topics: TopicCard[] } = $props();
</script>

<ul>
	{#each topics as topic (topic.slug)}
		<li class="card">
			{#if topic.photo}
				<img
					src="{PHOTOS}/{topic.photo_country}/{topic.photo.file}-800.webp"
					width={topic.photo.width}
					height={topic.photo.height}
					alt={topic.photo.alt}
					style:object-position={topic.photo.focus}
					loading="lazy"
				/>
			{/if}
			<div class="words">
				<h2><a href={localizeHref(`/topics/${topic.slug}`)}>{topic.name}</a></h2>
				<p>{topic.headline}</p>
				{#if topic.photo}
					<p class="credit muted"><PhotoCredit photo={topic.photo} /></p>
				{/if}
			</div>
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(18rem, 100%), 1fr));
		gap: 1.25rem;
	}
	li {
		position: relative;
		display: flex;
		flex-direction: column;
		overflow: hidden;
	}
	li:hover {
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
		gap: 0.4rem;
		padding: 1rem 1.25rem;
	}
	h2 {
		font-size: var(--fs-h3);
	}
	h2 a {
		color: var(--text);
	}
	/* The whole card is the link. */
	h2 a::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: var(--radius-card);
	}
	h2 a:focus-visible {
		outline: none;
	}
	h2 a:focus-visible::after {
		outline: 2px solid var(--accent);
		outline-offset: -2px;
	}
	/* Above the link that covers the card, so the credit's own links work. */
	.credit {
		position: relative;
		z-index: 1;
		align-self: start;
		margin-block-start: auto;
		padding-block-start: 0.4rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.5;
	}
</style>

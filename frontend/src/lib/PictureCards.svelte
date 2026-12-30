<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { PageCard } from '#lib/types.ts';

	/** Pages, each with its photo and its summary. `under`: the address they are at. */
	let {
		guides,
		under = '/guides',
		heading = 'h3',
		narrow = false
	}: {
		guides: Pick<PageCard, 'key' | 'title' | 'summary' | 'photo'>[];
		under?: string;
		heading?: 'h2' | 'h3';
		/** Five to a row on a wide screen, not four. */
		narrow?: boolean;
	} = $props();
</script>

<ul class={{ narrow }}>
	{#each guides as { key, title, summary, photo } (key)}
		<li>
			<a class="card" href={localizeHref(`${under}/${key}`)}>
				{#if photo}
					<img
						src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
						width={photo.width}
						height={photo.height}
						alt=""
						style:object-position={photo.focus}
						loading="lazy"
					/>
				{/if}
				<div>
					<svelte:element this={heading} class="title">{title}</svelte:element>
					<p class="muted small">{summary}</p>
				</div>
			</a>
			{#if photo}<p class="credit muted">{photo.caption}. <PhotoCredit {photo} /></p>{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(17rem, 100%), 1fr));
		gap: 1.75rem 1.5rem;
	}
	.narrow {
		grid-template-columns: repeat(auto-fill, minmax(min(12.5rem, 100%), 1fr));
	}
	li {
		display: flex;
		flex-direction: column;
	}
	a.card {
		flex: 1;
		overflow: hidden;
		color: var(--text);
	}
	a.card:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
		text-decoration: none;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 10;
		object-fit: cover;
		background: var(--surface-2);
	}
	div {
		padding: 1rem 1.15rem 1.2rem;
	}
	.title {
		font-size: var(--fs-h3);
		line-height: 1.3;
	}
	.title + p {
		margin-block-start: 0.4rem;
	}
	.credit {
		padding-block-start: 0.4rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
</style>

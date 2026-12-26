<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { ChildrensCard } from '#lib/types.ts';

	let { countries }: { countries: ChildrensCard[] } = $props();
</script>

<ul>
	{#each countries as { slug, name, photo } (slug)}
		<li>
			<a class="card" href={localizeHref(`/countries/${slug}/children`)}>
				{#if photo}
					<img
						src="{PHOTOS}/{slug}/{photo.file}-800.webp"
						width={photo.width}
						height={photo.height}
						alt=""
						style:object-position={photo.focus}
						loading="lazy"
					/>
				{/if}
				<b>{name}</b>
			</a>
			{#if photo}<p class="muted"><PhotoCredit {photo} /></p>{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(13rem, 45%), 1fr));
		gap: 1.25rem;
	}
	a.card {
		display: block;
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
		aspect-ratio: 3 / 2;
		object-fit: cover;
		background: var(--surface-2);
	}
	b {
		display: block;
		padding: 0.75rem 1rem;
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	p {
		padding-block-start: 0.35rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
</style>

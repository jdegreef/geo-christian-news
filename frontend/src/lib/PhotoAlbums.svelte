<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { src, wallHref } from '#lib/photos.ts';
	import type { PhotoPage } from '#lib/types.ts';

	/** The albums as one row of tall covers, which scrolls sideways when it doesn't fit. */
	let { albums }: { albums: PhotoPage['albums'] } = $props();
</script>

<nav aria-label={m.photos_albums()}>
	{#each albums as { slug, name, count, cover } (slug)}
		<a href={wallHref({ album: slug })}>
			{#if cover}
				<img src={src(cover, 800)} alt="" loading="lazy" style:object-position={cover.focus} />
			{/if}
			<span>
				<strong>{name}</strong>
				<small>{m.photos_number({ n: count })}</small>
			</span>
		</a>
	{/each}
</nav>

<style>
	nav {
		display: flex;
		gap: 0.75rem;
		overflow-x: auto;
		scroll-snap-type: x proximity;
		/* Room for the outline of a cover reached with the keyboard. */
		padding: 4px;
		margin: -4px;
	}
	a {
		position: relative;
		flex: 1 0 9.25rem;
		aspect-ratio: 4 / 5;
		overflow: hidden;
		scroll-snap-align: start;
		border-radius: var(--radius-card);
		background: #1a140d;
		color: #f8f1e4;
	}
	a:hover {
		text-decoration: none;
	}
	img {
		display: block;
		width: 100%;
		height: 100%;
		object-fit: cover;
		transition: transform 400ms ease;
	}
	a:hover img {
		transform: scale(1.04);
	}
	span {
		position: absolute;
		inset: auto 0 0;
		display: grid;
		padding: 3.5rem 0.9rem 0.75rem;
		background: linear-gradient(transparent, rgb(18 14 9 / 0.72) 45%, rgb(18 14 9 / 0.88));
	}
	strong {
		font: 600 1.125rem / 1.2 var(--font-display);
	}
	small {
		font-size: var(--fs-eyebrow);
	}
</style>

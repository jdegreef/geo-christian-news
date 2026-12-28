<script lang="ts">
	import { pushState, replaceState } from '$app/navigation';
	import { page } from '$app/state';
	import PhotoViewer from '#lib/PhotoViewer.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { photoHref, src, srcset, wallHref } from '#lib/photos.ts';
	import type { WallPhoto } from '#lib/types.ts';

	/**
	 * Whole photos in rows from one edge of the screen to the other, like the photo pages on the
	 * CA Network sites. Each is a link to its own page; with scripts it opens on the whole screen
	 * instead, at that page's address, so it can be shared and the Back button closes it.
	 */
	let {
		photos,
		total = photos.length,
		more,
		counts
	}: {
		photos: WallPhoto[];
		/** How many there are in all, when `photos` is only the first of them. */
		total?: number;
		/** Fetch the next ones. */
		more?: () => Promise<void>;
		/** How many photos each country has. With it, a tile after every 16 leads to a country's. */
		counts?: Record<string, number>;
	} = $props();

	const EVERY = 16;
	// A very wide or tall photo is held to a shape that a row can carry.
	const ratio = (photo: WallPhoto) => Math.min(2.2, Math.max(0.66, photo.width / photo.height));
	const id = (photo: WallPhoto) => `${photo.folder}/${photo.file}`;

	// The browser's history says which photo is open, so Back and Forward need nothing more.
	const at = $derived(photos.findIndex((photo) => id(photo) === page.state.photo));

	function open(event: MouseEvent, photo: WallPhoto) {
		if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
		event.preventDefault();
		pushState(photoHref(photo), { photo: id(photo) });
	}
	let fetching = false;
	async function move(by: 1 | -1) {
		if (fetching) return;
		let next = at + by;
		if (next >= photos.length && photos.length < total && more) {
			fetching = true;
			await more();
			fetching = false;
			// Closed while we waited, or the fetch failed.
			if (at < 0 || next >= photos.length) return;
		}
		next = (next + photos.length) % photos.length;
		replaceState(photoHref(photos[next]), { photo: id(photos[next]) });
	}
	function onclose() {
		if (page.state.photo) history.back();
	}
</script>

<ul>
	{#each photos as photo, i (id(photo))}
		<li style:--ratio={ratio(photo).toFixed(3)}>
			<a href={photoHref(photo)} onclick={(event) => open(event, photo)}>
				<img
					src={src(photo, 800)}
					srcset={srcset(photo)}
					sizes="(max-width: 767.98px) {i % 7 ? 60 : 100}vw, {Math.round(ratio(photo) * 23)}vw"
					alt={photo.alt}
					loading={i < 4 ? 'eager' : 'lazy'}
					style:object-position={photo.focus}
				/>
				<span class="caption">
					{photo.caption}
					{#if photo.country && !photo.caption.includes(photo.country.name)}
						<span class="country">{photo.country.name}</span>
					{/if}
				</span>
			</a>
		</li>
		{#if counts && photo.country && (i + 1) % EVERY === 0}
			<li class="stop">
				<h2>{photo.country.name}</h2>
				<a href={wallHref({ place: photo.country.slug })}>
					{counts[photo.country.slug] === 1
						? m.photos_one()
						: m.photos_number({ n: counts[photo.country.slug] })}
				</a>
				{#if photo.country.has_page}
					<a href={localizeHref(`/countries/${photo.country.slug}`)}>
						{m.photos_country({ country: photo.country.name })}
					</a>
				{/if}
			</li>
		{/if}
	{/each}
</ul>

<PhotoViewer
	photo={photos[at]}
	place={at + 1}
	{total}
	before={photos[at - 1]}
	after={photos[at + 1]}
	onmove={move}
	{onclose}
/>

<style>
	ul {
		--row: clamp(13rem, 19vw, 25rem);
		display: flex;
		flex-wrap: wrap;
	}
	/* Takes up what is left of the last row, so its photos keep their size. */
	ul::after {
		content: '';
		flex: 1000 0 0;
	}
	li {
		flex: var(--ratio) 1 calc(var(--ratio) * var(--row));
	}
	li > a {
		position: relative;
		display: block;
		height: 100%;
		overflow: hidden;
		background: var(--surface-2);
	}
	img {
		display: block;
		width: 100%;
		height: 100%;
		aspect-ratio: var(--ratio);
		object-fit: cover;
	}
	a:focus-visible {
		outline-offset: -4px;
		outline-width: 4px;
	}
	.caption {
		position: absolute;
		inset: auto 0 0;
		padding: 2.75rem 0.9rem 0.7rem;
		background: linear-gradient(transparent, rgb(18 14 9 / 0.75) 45%, rgb(18 14 9 / 0.88));
		color: #f8f1e4;
		font-size: var(--fs-small);
		font-weight: 600;
		line-height: 1.35;
	}
	.country {
		display: block;
		font-weight: 400;
	}
	.stop {
		flex: 1.2 1 calc(1.2 * var(--row));
		display: flex;
		flex-direction: column;
		justify-content: center;
		padding: 1rem 1.5rem;
		background: var(--accent-soft);
	}
	.stop a {
		height: auto;
		padding-block: 0.4rem;
		overflow: visible;
		background: none;
		font-weight: 600;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	/* With a mouse the wall is all pictures; words come to the one being pointed at. */
	@media (hover: hover) and (min-width: 768px) {
		.caption {
			opacity: 0;
			transition: opacity 200ms;
		}
		a:is(:hover, :focus-visible) .caption {
			opacity: 1;
		}
	}
	/* On a phone every seventh photo fills the width, with its caption. The others say theirs
	   when opened. */
	@media (max-width: 767.98px) {
		ul {
			--row: 31vw;
		}
		li:nth-child(7n + 1),
		.stop {
			flex-basis: 100%;
		}
		li:not(:nth-child(7n + 1)) .caption {
			display: none;
		}
	}
</style>

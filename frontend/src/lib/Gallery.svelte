<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { PHOTOS } from '#lib/site.ts';
	import type { Photo } from '#lib/types.ts';

	/** `folder`: where the files are, unless each photo names its own folder under /photos. */
	let {
		photos,
		folder,
		label
	}: { photos: (Photo & { folder?: string })[]; folder?: string; label: string } = $props();
</script>

<!-- Rows of equal height on a computer. On a phone, one strip to swipe; focusable for keyboards. -->
<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
<div role="region" aria-label={label} tabindex="0">
	{#each photos as photo (photo.file)}
		{const path = $derived(`${folder ?? `${PHOTOS}/${photo.folder}`}/${photo.file}`)}
		<figure style:--ratio={photo.width / photo.height}>
			<img
				src="{path}-800.webp"
				srcset="{path}-800.webp 800w, {path}-1600.webp 1600w"
				sizes="(min-width: 768px) {Math.round((photo.width / photo.height) * 340)}px, 85vw"
				width={photo.width}
				height={photo.height}
				alt={photo.alt}
				loading="lazy"
			/>
			<figcaption>
				{photo.caption}
				<small class="muted"><PhotoCredit {photo} /></small>
			</figcaption>
		</figure>
	{/each}
</div>

<style>
	div {
		display: flex;
		gap: 1rem;
		overflow-x: auto;
		scroll-snap-type: x proximity;
	}
	figure {
		flex: none;
		width: min(85%, calc(var(--ratio) * 20rem));
		scroll-snap-align: start;
	}
	img {
		display: block;
		width: 100%;
		height: 16rem;
		object-fit: cover;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	figcaption {
		padding-block: 0.6rem 0.5rem;
		font-size: var(--fs-small);
		line-height: 1.45;
	}
	small {
		display: block;
		font-size: var(--fs-eyebrow);
	}
	@media (min-width: 768px) {
		div {
			flex-wrap: wrap;
			overflow: visible;
			row-gap: 1.25rem;
		}
		/* Growing in step with its shape keeps every photo in a row the same height. */
		figure {
			flex: var(--ratio) 1 calc(var(--ratio) * 15rem);
			max-width: calc(var(--ratio) * 24rem);
		}
		img {
			height: auto;
			aspect-ratio: var(--ratio);
		}
	}
</style>

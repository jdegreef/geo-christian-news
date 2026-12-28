<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { PHOTOS } from '#lib/site.ts';
	import type { Photo } from '#lib/types.ts';

	/**
	 * One of our photos beside or between paragraphs, whole: old paintings and portraits are
	 * never cropped. A tall one sits at the side of the text where there is room.
	 */
	let {
		photo,
		eager = false,
		aside = true,
		note
	}: {
		photo: Photo;
		eager?: boolean;
		/** Let a tall photo sit beside the text. */
		aside?: boolean;
		/** Words to put before the caption. */
		note?: string;
	} = $props();

	const ratio = $derived(photo.width / photo.height);
	const src = $derived(`${PHOTOS}/${photo.folder}/${photo.file}`);
</script>

<figure class={{ tall: aside && ratio < 1.1 }} style:--ratio={ratio}>
	<img
		src="{src}-800.webp"
		srcset="{src}-800.webp {Math.round(800 * Math.min(1, ratio))}w, {src}-1600.webp {photo.width}w"
		sizes={aside && ratio < 1.1
			? '(min-width: 600px) 18rem, 90vw'
			: '(min-width: 900px) 44rem, 90vw'}
		width={photo.width}
		height={photo.height}
		alt={photo.alt}
		loading={eager ? 'eager' : 'lazy'}
	/>
	<figcaption>
		{#if note}{note}{/if}
		{photo.caption}
		<small class="muted"><PhotoCredit {photo} /></small>
	</figcaption>
</figure>

<style>
	figure {
		/* No taller than most screens, whatever its shape. */
		max-width: min(100%, calc(var(--ratio) * 34rem));
		margin-block: 1.5rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	figcaption {
		padding-block-start: 0.6rem;
		font-size: var(--fs-small);
		line-height: 1.45;
	}
	small {
		display: block;
		font-size: var(--fs-eyebrow);
	}
	@media (min-width: 600px) {
		.tall {
			float: inline-end;
			width: min(42%, 18rem);
			margin-block: 0.4rem 1rem;
			margin-inline-start: 1.75rem;
		}
	}
</style>

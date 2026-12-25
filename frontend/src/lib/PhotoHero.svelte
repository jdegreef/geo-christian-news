<script lang="ts">
	import type { Snippet } from 'svelte';

	/** A full-width photo with words over its lower half. `src` is the path without size and ending. */
	let {
		src,
		alt,
		width,
		height,
		children,
		credit
	}: {
		src: string;
		alt: string;
		width: number;
		height: number;
		children: Snippet;
		credit: Snippet;
	} = $props();
</script>

<section>
	<img
		src="{src}-1600.webp"
		srcset="{src}-800.webp 800w, {src}-1600.webp 1600w"
		sizes="max(100vw, 120svh)"
		{width}
		{height}
		{alt}
		fetchpriority="high"
	/>
	<div class="words col">
		{@render children()}
		<p class="credit">{@render credit()}</p>
	</div>
</section>

<style>
	section {
		position: relative;
		display: grid;
		align-items: end;
		min-height: min(82svh, 800px);
		background: #1a140d;
		color: #f8f1e4;
		overflow: hidden;
	}
	img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		object-position: center 30%;
	}
	/* Darkens the foot of the photo for the words and leaves the faces clear. */
	section::after {
		content: '';
		position: absolute;
		inset: 0;
		background: linear-gradient(
			to top,
			rgb(18 14 9 / 0.94),
			rgb(18 14 9 / 0.68) 40%,
			rgb(18 14 9 / 0.08) 66%,
			transparent
		);
	}
	.words {
		position: relative;
		z-index: 1;
		padding-block: 3rem 1.25rem;
	}
	section :global(h1) {
		max-width: 24ch;
		font-size: clamp(2rem, 4.75vw, 3.5rem);
		line-height: 1.05;
	}
	section :global(.lead) {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
		line-height: 1.5;
	}
	section :global(a:focus-visible) {
		outline-color: #f8f1e4;
	}
	.credit {
		margin-block-start: 1.5rem;
		font-size: var(--fs-eyebrow);
		max-width: none;
		opacity: 0.85;
	}
	.credit :global(a) {
		color: inherit;
		text-decoration: underline;
	}
</style>

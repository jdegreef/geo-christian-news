<script lang="ts">
	import { onMount, type Snippet } from 'svelte';
	import Icon from '#lib/Icon.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import type { Photo } from '#lib/types.ts';

	/**
	 * A full-width photo with words over its lower half. With more than one photo it is a
	 * slideshow that works like the ones on Snow North and Mountain Bike West, only slower:
	 * a cross-fade every 6 seconds, back, next and pause buttons, a count, and a swipe on a phone.
	 *
	 * Only the first photo is in the page the server sends. Each later one is fetched just
	 * before its turn, and the picture changes only once it has arrived. The slideshow does
	 * not start by itself for a reader who asks for less motion or to save data, and on a
	 * phone it rests after a few photos, so an open page does not go on downloading.
	 */
	let {
		photos,
		folder,
		children,
		tall = false,
		part = false
	}: {
		photos: Photo[];
		folder: string;
		children: Snippet;
		/** Fill the screen under the menu bar. */
		tall?: boolean;
		/** On a phone, take only part of the screen. */
		part?: boolean;
	} = $props();

	const SECONDS = 6;
	const PHONE_CHANGES = 6;

	// The order photos are shown in, as places in `photos`. Shuffled in the browser, first one kept.
	let shuffled = $state<number[]>();
	const order = $derived(shuffled ?? photos.map((_, i) => i));
	let turn = $state(0);
	let ready = $state(false);
	let playing = $state(false);
	let hidden = $state(false);
	let focused = $state(false);
	let changesLeft = Infinity;

	let wanted = $state<Record<number, boolean>>({ 0: true });
	let arrived = $state<Record<number, boolean>>({ 0: true });
	let broken = $state<Record<number, boolean>>({});
	/** The photo in view. It trails `turn` until that photo has arrived. */
	let showing = $state(0);
	const photo = $derived(photos[showing]);

	const after = (from: number, by: number) => {
		let next = from;
		do next = (next + by + order.length) % order.length;
		while (broken[order[next]] && next !== from);
		return next;
	};
	function step(by: number) {
		turn = after(turn, by);
		wanted[order[turn]] = true;
	}
	function choose(by: number) {
		playing = false;
		step(by);
	}

	$effect(() => {
		if (arrived[order[turn]]) showing = order[turn];
	});
	$effect(() => {
		if (!playing || hidden || focused) return;
		const next = after(turn, 1);
		wanted[order[next]] = true;
		// This runs again when the next photo arrives, so a slow connection waits for it.
		if (!arrived[order[next]]) return;
		const timer = setTimeout(() => {
			step(1);
			changesLeft -= 1;
			if (changesLeft <= 0) playing = false;
		}, SECONDS * 1000);
		return () => clearTimeout(timer);
	});

	let section: HTMLElement;
	onMount(() => {
		if (photos.length < 2) return;
		const first = section.querySelector('img')!;
		const rest = photos.map((_, i) => i).slice(1);
		for (let i = rest.length - 1; i > 0; i--) {
			const j = Math.floor(Math.random() * (i + 1));
			[rest[i], rest[j]] = [rest[j], rest[i]];
		}
		shuffled = [0, ...rest];
		// The first photo may have failed before this script was listening.
		if (first.complete && !first.naturalWidth) {
			broken[0] = true;
			step(1);
		}
		ready = true;

		const connection = (navigator as Navigator & { connection?: { saveData?: boolean } })
			.connection;
		const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
		if (matchMedia('(max-width: 767.98px)').matches) changesLeft = PHONE_CHANGES;
		const start = () => {
			playing = !still && !connection?.saveData;
		};
		if (document.readyState === 'complete') start();
		else addEventListener('load', start, { once: true });
		return () => removeEventListener('load', start);
	});

	// Listening here, not on each photo: the server would write a photo's handler into the page,
	// where the security policy blocks it. These events do not bubble, so they are captured.
	const place = (event: Event) => Number((event.target as HTMLElement).dataset.place);
	function loaded(event: Event) {
		arrived[place(event)] = true;
	}
	function failed(event: Event) {
		const i = place(event);
		broken[i] = true;
		if (order[turn] === i) step(1);
	}
	function toggle() {
		playing = !playing;
		changesLeft = Infinity;
	}

	let touch = { x: 0, y: 0 };
	function touchstart(event: TouchEvent) {
		touch = { x: event.touches[0].clientX, y: event.touches[0].clientY };
	}
	function touchend(event: TouchEvent) {
		const x = event.changedTouches[0].clientX - touch.x;
		const y = event.changedTouches[0].clientY - touch.y;
		if (ready && Math.abs(x) > 50 && Math.abs(x) > 2 * Math.abs(y)) choose(x < 0 ? 1 : -1);
	}
</script>

<svelte:document onvisibilitychange={() => (hidden = document.hidden)} />

<!-- The swipe is an extra: the buttons do the same. -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<section
	class={{ tall, part }}
	bind:this={section}
	onloadcapture={loaded}
	onerrorcapture={failed}
	ontouchstart={touchstart}
	ontouchend={touchend}
>
	{#each photos as slide, i (slide.file)}
		{#if wanted[i]}
			<img
				class={['photo', { on: i === showing }]}
				src="{folder}/{slide.file}-1600.webp"
				srcset="{folder}/{slide.file}-800.webp 800w, {folder}/{slide.file}-1600.webp 1600w"
				sizes="max(100vw, 120svh)"
				width={slide.width}
				height={slide.height}
				alt={i === showing ? slide.alt : ''}
				aria-hidden={i !== showing}
				fetchpriority={i === 0 ? 'high' : 'low'}
				style:object-position={slide.focus}
				data-place={i}
			/>
		{/if}
	{/each}
	<div class="words col">
		{@render children()}
		<div class="foot">
			<p class="credit">{photo.caption}<br /><PhotoCredit {photo} /></p>
			{#if ready}
				<p class="unseen" aria-live={playing ? 'off' : 'polite'}>{photo.alt}</p>
			{/if}
			{#if ready}
				<div
					class="controls"
					role="group"
					aria-label={m.photos()}
					onfocusin={(event) => (focused = (event.target as Element).matches(':focus-visible'))}
					onfocusout={() => (focused = false)}
				>
					<button aria-label={m.photo_previous()} onclick={() => choose(-1)}>
						<Icon name="previous" />
					</button>
					<span>
						{m.photo_count({ n: order.indexOf(showing) + 1, total: photos.length })}
					</span>
					<button aria-label={m.photo_next()} onclick={() => choose(1)}>
						<Icon name="next" />
					</button>
					<button aria-label={playing ? m.photo_pause() : m.photo_play()} onclick={toggle}>
						<Icon name={playing ? 'pause' : 'play'} />
					</button>
				</div>
			{/if}
		</div>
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
		touch-action: pan-y pinch-zoom;
	}
	section.tall {
		min-height: calc(100svh - 4.1rem - 1px);
	}
	/* Leaves room on a phone's first screen for the start of what follows. */
	@media (max-width: 639.98px) {
		section.part {
			min-height: 58svh;
		}
	}
	.photo {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		opacity: 0;
		transition: opacity 1400ms ease;
	}
	.photo.on {
		opacity: 1;
	}
	/* Darkens the corner of the photo behind the words and leaves the rest clear. */
	section::after {
		content: '';
		position: absolute;
		inset: 0;
		background:
			linear-gradient(to top, rgb(18 14 9 / 0.8), rgb(18 14 9 / 0.45) 22%, transparent 50%),
			linear-gradient(to top right, rgb(18 14 9 / 0.75), rgb(18 14 9 / 0.62) 38%, transparent 66%);
		pointer-events: none;
	}
	.words {
		position: relative;
		z-index: 1;
		padding-block: 3rem 1.25rem;
		/* Keeps the words readable over the palest photo. */
		text-shadow:
			0 0 0.12em rgb(18 14 9 / 0.75),
			0 0 0.35em rgb(18 14 9 / 0.75),
			0 0 0.8em rgb(18 14 9 / 0.75);
	}
	section :global(.btn) {
		text-shadow: none;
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
	section :global(:focus-visible) {
		outline-color: #f8f1e4;
	}
	.foot {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: 0.75rem 1.5rem;
		margin-block-start: 1.5rem;
	}
	/* Room for the longest, so the headline stays put as captions change. */
	.credit {
		flex: 1 1 16rem;
		max-width: none;
		min-height: 3.1em;
		font-size: var(--fs-eyebrow);
		line-height: 1.55;
	}
	@media (max-width: 767.98px) {
		/* The words fill the width here, so the shade does too. */
		section::after {
			background: linear-gradient(
				to top,
				rgb(18 14 9 / 0.92),
				rgb(18 14 9 / 0.7) 42%,
				rgb(18 14 9 / 0.54) 58%,
				transparent 76%
			);
		}
		.credit {
			min-height: 4.65em;
		}
	}
	.controls {
		display: flex;
		align-items: center;
		border-radius: var(--radius-pill);
		background: rgb(18 14 9 / 0.55);
		font-size: var(--fs-small);
		font-variant-numeric: tabular-nums;
	}
	.controls span {
		min-width: 4.2em;
		text-align: center;
	}
	button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		border: 0;
		border-radius: var(--radius-pill);
		background: none;
		color: inherit;
		cursor: pointer;
	}
	button:hover {
		background: rgb(248 241 228 / 0.15);
	}
</style>

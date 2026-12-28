<script lang="ts">
	import Icon from '#lib/Icon.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { src, srcset } from '#lib/photos.ts';
	import type { WallPhoto } from '#lib/types.ts';

	/**
	 * A photo on the whole screen, like the viewer on the CA Network sites: arrows, arrow keys or
	 * a swipe move to the next one, and Escape, the close button or a click beside it closes it.
	 */
	let {
		photo,
		place,
		total,
		before,
		after,
		onmove,
		onclose
	}: {
		/** The photo to show, or undefined for none. */
		photo: WallPhoto | undefined;
		/** Its place among them all, counted from 1. */
		place: number;
		total: number;
		/** Its neighbours, fetched ahead. */
		before?: WallPhoto;
		after?: WallPhoto;
		onmove: (by: 1 | -1) => void;
		onclose: () => void;
	} = $props();

	let dialog = $state<HTMLDialogElement>();
	$effect(() => {
		if (photo && !dialog?.open) dialog?.showModal();
		else if (!photo && dialog?.open) dialog.close();
	});
	$effect(() => {
		if (!photo) return;
		for (const next of [after, before])
			if (next) Object.assign(new Image(), { sizes: '100vw', srcset: srcset(next) });
	});

	function onkeydown(event: KeyboardEvent) {
		if (event.altKey || event.ctrlKey || event.metaKey) return;
		if (event.key === 'ArrowRight') onmove(1);
		else if (event.key === 'ArrowLeft') onmove(-1);
		else return;
		event.preventDefault();
	}
	function onclick(event: MouseEvent) {
		const at = event.target as HTMLElement;
		if (at === dialog || 'around' in at.dataset) dialog?.close();
	}

	let touch: { x: number; y: number } | undefined;
	function ontouchstart(event: TouchEvent) {
		// Two fingers are zooming in, not turning the page.
		const zoomed = event.touches.length > 1 || (visualViewport?.scale ?? 1) > 1.05;
		const { clientX: x, clientY: y } = event.touches[0];
		touch = zoomed ? undefined : { x, y };
	}
	function ontouchend(event: TouchEvent) {
		if (!touch) return;
		const x = event.changedTouches[0].clientX - touch.x;
		const y = event.changedTouches[0].clientY - touch.y;
		touch = undefined;
		if (Math.abs(x) > 50 && Math.abs(x) > 2 * Math.abs(y)) onmove(x < 0 ? 1 : -1);
	}
</script>

<!-- The clicks and swipes are extras: the buttons and keys do the same. -->
<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<dialog
	bind:this={dialog}
	aria-label={m.photos_viewer()}
	{onkeydown}
	{onclick}
	{ontouchstart}
	{ontouchend}
	{onclose}
>
	{#if photo}
		{#key photo}
			<img class="glow" src={src(photo, 800)} alt="" />
		{/key}
		<div class="bar">
			<span aria-live="polite">{m.photo_count({ n: place, total })}</span>
			<button aria-label={m.photos_close()} onclick={() => dialog?.close()}>
				<Icon name="close" size={22} />
			</button>
		</div>
		<div class="stage" data-around>
			{#key photo}
				<img
					src={src(photo, 1600)}
					srcset={srcset(photo)}
					sizes="100vw"
					width={photo.width}
					height={photo.height}
					alt={photo.alt}
				/>
			{/key}
			{#if total > 1}
				<button class="previous" aria-label={m.photo_previous()} onclick={() => onmove(-1)}>
					<Icon name="previous" size={24} />
				</button>
				<button class="next" aria-label={m.photo_next()} onclick={() => onmove(1)}>
					<Icon name="next" size={24} />
				</button>
			{/if}
		</div>
		<div class="about" aria-live="polite">
			<p class="caption">{photo.caption}</p>
			<p class="credit">
				{#if photo.country && !photo.caption.includes(photo.country.name)}
					{photo.country.name}.
				{/if}
				<PhotoCredit {photo} />
			</p>
			{#if photo.country?.has_page}
				<a class="country" href={localizeHref(`/countries/${photo.country.slug}`)}>
					{m.photos_country({ country: photo.country.name })}
				</a>
			{/if}
		</div>
	{/if}
</dialog>

<style>
	dialog {
		width: 100vw;
		height: 100dvh;
		max-width: none;
		max-height: none;
		padding: 0;
		border: 0;
		overflow: hidden;
		background: #14100b;
		color: #f8f1e4;
	}
	dialog[open] {
		display: grid;
		grid-template-rows: auto minmax(0, 1fr) auto;
	}
	:global(html:has(dialog[open] .stage)) {
		overflow: hidden;
	}
	/* The photo itself, blurred and dimmed, so the room around it takes on its colours. */
	.glow {
		position: absolute;
		inset: -10%;
		width: 120%;
		height: 120%;
		object-fit: cover;
		filter: blur(48px) brightness(0.32);
		pointer-events: none;
	}
	.bar,
	.about {
		position: relative;
		padding-inline: max(1rem, env(safe-area-inset-left)) max(1rem, env(safe-area-inset-right));
	}
	.bar {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding-block: max(0.6rem, env(safe-area-inset-top)) 0.6rem;
		font-size: var(--fs-small);
		font-variant-numeric: tabular-nums;
	}
	button {
		display: grid;
		place-items: center;
		width: 46px;
		height: 46px;
		padding: 0;
		border: 1px solid rgb(248 241 228 / 0.3);
		border-radius: 50%;
		background: rgb(18 14 9 / 0.55);
		color: inherit;
		cursor: pointer;
	}
	button:hover {
		background: rgb(18 14 9 / 0.85);
	}
	dialog :focus-visible {
		outline-color: #f8f1e4;
	}
	.stage {
		position: relative;
		display: grid;
		grid-template: minmax(0, 1fr) / minmax(0, 1fr);
		place-items: center;
		padding-inline: 5rem;
	}
	.stage img {
		width: auto;
		height: auto;
		max-width: 100%;
		max-height: 100%;
		border-radius: var(--radius-sm);
		animation: arrive 300ms ease both;
	}
	@keyframes arrive {
		from {
			opacity: 0;
			transform: scale(0.98);
		}
	}
	.previous,
	.next {
		position: absolute;
		inset-block-start: calc(50% - 23px);
	}
	.previous {
		inset-inline-start: 1rem;
	}
	.next {
		inset-inline-end: 1rem;
	}
	:global([dir='rtl']) :is(.previous, .next) {
		transform: scaleX(-1);
	}
	.about {
		display: grid;
		justify-items: center;
		gap: 0.2rem;
		padding-block: 0.9rem max(1rem, env(safe-area-inset-bottom));
		text-align: center;
	}
	.caption {
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
		text-wrap: balance;
	}
	.credit {
		font-size: var(--fs-small);
		line-height: 1.5;
	}
	.country {
		padding-block: 0.4rem;
		color: inherit;
		font-weight: 600;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	@media (max-width: 767.98px) {
		.stage {
			padding-inline: 0;
		}
		.stage img {
			border-radius: 0;
		}
		.previous {
			inset-inline-start: 0.6rem;
		}
		.next {
			inset-inline-end: 0.6rem;
		}
	}
</style>

<script lang="ts">
	import { onMount, type Snippet } from 'svelte';
	import DownloadButton from '#lib/DownloadButton.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { slideAsPicture } from '#lib/slides/canvas.ts';
	import { HEIGHT, WIDTH, type Slide } from '#lib/slides/slide.ts';

	/** A picture made in the reader's browser, to send or download. */
	let {
		slide,
		width,
		file,
		words,
		alt = slide.title,
		widest,
		more
	}: {
		slide: Slide;
		/** In pixels. */
		width: number;
		/** The name it is saved under. */
		file: string;
		/** What goes with it when it is sent. */
		words: string;
		alt?: string;
		/** The most room it may take on the page, as a CSS width. */
		widest?: string;
		/** Other things to do with it. */
		more?: Snippet;
	} = $props();
	const size = $derived(slide.size ?? { w: WIDTH, h: HEIGHT });

	// What the page shows is the very file the reader gets.
	let picture = $state.raw<{ url: string; blob: Blob }>();
	let failed = $state(false);
	$effect(() => {
		let url = '';
		let old = false;
		picture = undefined;
		failed = false;
		slideAsPicture(slide, width).then(
			(blob) => {
				if (old) return;
				url = URL.createObjectURL(blob);
				picture = { url, blob };
			},
			(cause) => {
				console.error('Picture not made', cause);
				if (!old) failed = true;
			}
		);
		return () => {
			old = true;
			URL.revokeObjectURL(url);
		};
	});

	// Phones can hand the picture straight to WhatsApp and the rest. Many computers can't.
	let canShare = $state(false);
	let shareFailed = $state(false);
	onMount(() => {
		const sample = new File([''], 'a.jpg', { type: 'image/jpeg' });
		canShare = navigator.canShare?.({ files: [sample] }) ?? false;
	});
	async function share(blob: Blob) {
		shareFailed = false;
		try {
			await navigator.share({
				files: [new File([blob], file, { type: 'image/jpeg' })],
				text: words
			});
		} catch (cause) {
			// The reader closing the share sheet is not a failure.
			shareFailed = !(cause instanceof DOMException && cause.name === 'AbortError');
		}
	}
</script>

<div>
	<div
		class="picture"
		style:aspect-ratio="{size.w} / {size.h}"
		style:max-width={widest}
		aria-busy={!picture && !failed}
	>
		{#if picture}<img src={picture.url} {alt} />{/if}
	</div>
	<div class="actions no-print">
		{#if picture}
			{const { blob } = $derived(picture)}
			{#if canShare}
				<button class="btn btn-solid" onclick={() => share(blob)}>{m.share_send()}</button>
			{/if}
			<DownloadButton label={m.share_download()} {file} make={async () => blob} solid={!canShare} />
			{@render more?.()}
		{/if}
		<span class="small" role="status">
			{failed ? m.download_failed() : shareFailed ? m.share_failed() : ''}
		</span>
	</div>
</div>

<style>
	.picture {
		overflow: hidden;
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		background: var(--surface-2);
	}
	img {
		display: block;
		width: 100%;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		min-height: 44px;
		margin-block-start: 1rem;
	}
</style>

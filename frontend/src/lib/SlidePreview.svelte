<script lang="ts">
	import { drawSlide } from '#lib/slides/canvas.ts';
	import { plain, type Slide } from '#lib/slides/slide.ts';

	let { slide, width = 1600 }: { slide: Slide; width?: number } = $props();
	let canvas: HTMLCanvasElement;
	let turn = 0;

	/** Every word on the slide, for a reader who can't see it. */
	const words = $derived([
		slide.title,
		...slide.parts.flatMap((part) =>
			part.kind === 'text' && !slide.title.includes(plain(part)) ? [plain(part)] : []
		)
	]);

	$effect(() => {
		// If the slide changes while one is being drawn, only the newer one may be shown.
		const mine = ++turn;
		drawSlide(slide, width).then(
			(drawn) => {
				if (mine !== turn) return;
				canvas.width = drawn.width;
				canvas.height = drawn.height;
				canvas.getContext('2d')!.drawImage(drawn, 0, 0);
			},
			(cause) => console.error('Slide not drawn', cause)
		);
	});
</script>

<div role="img" aria-label={words.join('. ')}><canvas bind:this={canvas}></canvas></div>

<style>
	canvas {
		display: block;
		width: 100%;
		aspect-ratio: 16 / 9;
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		background: var(--surface-2);
	}
</style>

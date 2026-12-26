<script lang="ts">
	import { drawSlide } from '#lib/slides/canvas.ts';
	import type { Slide } from '#lib/slides/slide.ts';

	let { slide, width = 1600 }: { slide: Slide; width?: number } = $props();
	let canvas: HTMLCanvasElement;
	let turn = 0;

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

<div role="img" aria-label={slide.title}><canvas bind:this={canvas}></canvas></div>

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

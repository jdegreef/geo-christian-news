<script lang="ts">
	import map from '#lib/map.json';

	interface MapPlace {
		slug: string;
		name: string;
		/** Its shade, from 1 to 4. None: not enough figures. */
		step?: number;
		/** The figure in words. */
		text: string;
	}
	let { places, label, hint }: { places: MapPlace[]; label: string; hint: string } = $props();

	const shapes: Record<string, { x: number; y: number; small: boolean; d: string } | undefined> =
		map.countries;
	let active = $state<string>();
	/** Countries with nothing to say here. Without them there would be holes in the map. */
	const others = $derived.by(() => {
		const named = new Set(places.map((p) => p.slug));
		return Object.entries(shapes).flatMap(([slug, shape]) =>
			shape && !named.has(slug) ? [shape.d] : []
		);
	});
	const shown = $derived(places.find((p) => p.slug === active));
</script>

<!-- The lists below the map hold the same figures, for a keyboard or a screen reader. -->
<svg viewBox={map.world.join(' ')} role="img" aria-label={label}>
	<path class="land" d={map.rest} />
	{#each others as d (d)}<path class="land" {d} />{/each}
	{#each places as place (place.slug)}
		{const shape = $derived(shapes[place.slug])}
		{#if shape}
			<g
				role="presentation"
				data-slug={place.slug}
				data-step={place.step}
				class={{ active: place.slug === active }}
				onpointerenter={() => (active = place.slug)}
			>
				<path d={shape.d} />
				{#if shape.small}<path class="dot" d="M{shape.x} {shape.y}h0" />{/if}
			</g>
		{/if}
	{/each}
	{#if shown}
		<path class="ring" d={shapes[shown.slug]?.d} />
	{/if}
</svg>
<p class="readout">
	{#if shown}<b>{shown.name}</b> {shown.text}{:else}<span class="muted">{hint}</span>{/if}
</p>

<style>
	svg {
		display: block;
		width: 100%;
		aspect-ratio: 9119 / 4309;
		margin-block: 1.25rem 0.5rem;
	}
	path {
		fill: var(--shade, var(--border));
		stroke: var(--bg);
		stroke-width: 0.75px;
		stroke-linejoin: round;
		vector-effect: non-scaling-stroke;
	}
	g[data-step='1'] {
		--shade: var(--step-1);
	}
	g[data-step='2'] {
		--shade: var(--step-2);
	}
	g[data-step='3'] {
		--shade: var(--step-3);
	}
	g[data-step='4'] {
		--shade: var(--step-4);
	}
	.dot {
		stroke: var(--shade, var(--border-strong));
		stroke-width: 5px;
		stroke-linecap: round;
	}
	.active .dot {
		stroke-width: 9px;
	}
	.ring {
		fill: none;
		stroke: var(--text);
		stroke-width: 1.5px;
		pointer-events: none;
	}
	.readout {
		min-height: 1.65em;
		max-width: none;
	}
</style>

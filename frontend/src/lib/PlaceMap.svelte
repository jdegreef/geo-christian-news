<script lang="ts">
	import map from '#lib/map.json';

	/** Where a country is: its part of the world, with the country itself picked out. */
	let { slug }: { slug: string } = $props();

	const shapes: Record<
		string,
		{ region: string; x: number; y: number; small: boolean; d: string } | undefined
	> = map.countries;
	const place = $derived(shapes[slug]);
	const land = $derived(
		map.rest +
			Object.entries(shapes)
				.filter(([other]) => other !== slug)
				.map(([, shape]) => shape!.d)
				.join('')
	);
	// Kiribati lies across the edge of the map. It belongs beside the rest of Oceania.
	const MAP_WIDTH = 10_000;
	const x = $derived(place ? (place.x < 0 ? place.x + MAP_WIDTH : place.x) : 0);
	/** Too small to see, or islands so small that the map draws few of them or none. */
	const dotted = $derived(place && (place.small || place.d.length < 35));
	/** The region, moved along if the country would be at its edge or outside it. */
	const view = $derived.by(() => {
		if (!place) return map.world;
		const [left, top, width, height] = map.views[place.region as keyof typeof map.views];
		const slide = (start: number, size: number, at: number) =>
			Math.min(Math.max(start, at - size * 0.85), at - size * 0.15);
		return [slide(left, width, x), slide(top, height, place.y), width, height];
	});
</script>

<!-- The words beside it name the country, so there is nothing more here for a screen reader. -->
{#if place}
	<svg viewBox={view.join(' ')} aria-hidden="true">
		<path class="land" d={land} />
		<path class="place" d={place.d} />
		{#if dotted}
			<path class="ring" d="M{x} {place.y}h0" />
			<path class="dot" d="M{x} {place.y}h0" />
		{/if}
	</svg>
{/if}

<style>
	svg {
		display: block;
		width: 100%;
		max-height: 30rem;
	}
	path {
		vector-effect: non-scaling-stroke;
		stroke-linejoin: round;
		stroke-linecap: round;
		stroke: var(--band);
		stroke-width: 0.75px;
	}
	.land {
		fill: var(--border-strong);
		fill-opacity: 0.3;
	}
	.place {
		fill: var(--bar-strong);
	}
	.ring {
		stroke: var(--bar);
		stroke-width: 26px;
		stroke-opacity: 0.6;
	}
	.dot {
		stroke: var(--bar-strong);
		stroke-width: 11px;
	}
</style>

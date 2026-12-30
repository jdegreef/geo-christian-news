<script lang="ts">
	import map from '#lib/map.json';
	import { m } from '#lib/paraglide/messages.js';
	import { project } from '#lib/project.ts';
	import type { Lesson } from '#lib/types.ts';

	/** The places in one part of a course, numbered on as much of the map as holds them all. */
	let { places }: { places: Lesson['places'] } = $props();

	// The least of the map to show, and the room to leave around the places, in map units.
	const CLOSEST = 1100;
	const ROOM = 170;
	const SHAPE = 1.9;

	const land =
		map.rest +
		Object.values(map.countries)
			.map((c) => c.d)
			.join('');
	const spots = $derived(places.map(({ at }) => project(...at)));
	const view = $derived.by(() => {
		const xs = spots.map(({ x }) => x);
		const ys = spots.map(({ y }) => y);
		const [left, right] = [Math.min(...xs) - ROOM, Math.max(...xs) + ROOM];
		const [top, bottom] = [Math.min(...ys) - ROOM, Math.max(...ys) + ROOM];
		const width = Math.max(right - left, (bottom - top) * SHAPE, CLOSEST);
		return [(left + right - width) / 2, (top + bottom - width / SHAPE) / 2, width, width / SHAPE];
	});
	/** One hundredth of the width, so that a dot is as large however near the map is. */
	const unit = $derived(view[2] / 100);

	/** Where the numbers go: at their places, but pushed apart where two would touch. */
	const pins = $derived.by(() => {
		const gap = 4.4 * unit;
		const at = spots.map((spot) => ({ ...spot }));
		for (let round = 0; round < 60; round++) {
			for (let i = 0; i < at.length; i++) {
				for (let j = 0; j < i; j++) {
					const [dx, dy] = [at[i].x - at[j].x || 0.1, at[i].y - at[j].y || 0.1];
					const apart = Math.hypot(dx, dy);
					if (apart >= gap) continue;
					const push = (gap - apart) / 2 / apart;
					at[i] = { x: at[i].x + dx * push, y: at[i].y + dy * push };
					at[j] = { x: at[j].x - dx * push, y: at[j].y - dy * push };
				}
			}
		}
		return at;
	});
</script>

<figure>
	<svg viewBox={view.join(' ')} role="img" aria-label={m.learn_places_map()} data-chart>
		<path class="land" d={land} />
		{#each spots as spot, i (i)}
			<path class="stem" d="M{spot.x} {spot.y}L{pins[i].x} {pins[i].y}" />
			<circle class="spot" cx={spot.x} cy={spot.y} r={0.45 * unit} />
		{/each}
		{#each pins as pin, i (i)}
			<circle class="pin" cx={pin.x} cy={pin.y} r={2 * unit} />
			<text x={pin.x} y={pin.y} dy="0.36em" font-size={2.3 * unit}>{i + 1}</text>
		{/each}
	</svg>
	<ol>
		{#each places as { name } (name)}<li>{name}</li>{/each}
	</ol>
	<figcaption class="muted">
		<a class="source" href="https://www.naturalearthdata.com/">{m.map_credit()}</a>
	</figcaption>
</figure>

<style>
	svg {
		display: block;
		width: 100%;
		border: 1px solid var(--border);
		border-radius: var(--radius-card);
		background: var(--bg);
	}
	path {
		vector-effect: non-scaling-stroke;
	}
	/* Edged in its own colour, so that no borders show: today's would be wrong for the past. */
	.land {
		fill: var(--border);
		stroke: var(--border);
		stroke-width: 1px;
	}
	.stem {
		stroke: var(--bar-strong);
		stroke-width: 1.5px;
	}
	.spot {
		fill: var(--bar-strong);
	}
	.pin {
		fill: var(--surface);
		stroke: var(--bar-strong);
		stroke-width: 1.5px;
		vector-effect: non-scaling-stroke;
	}
	text {
		fill: var(--text);
		font-family: var(--font-sans);
		font-weight: 700;
		text-anchor: middle;
	}
	ol {
		columns: 11rem;
		margin-block-start: 0.9rem;
		padding-inline-start: 1.5rem;
		list-style: decimal;
	}
	li {
		break-inside: avoid;
	}
	li::marker {
		color: var(--muted);
		font-weight: 700;
	}
	figcaption {
		font-size: var(--fs-eyebrow);
	}
</style>

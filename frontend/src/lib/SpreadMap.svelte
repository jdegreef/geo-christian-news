<script lang="ts" module>
	import type { Milestone } from '#lib/types.ts';

	const STARTS = [0, 300, 1000, 1490, 1700, 1850];

	/** The milestones divided into periods, each with the place of its first in the whole list. */
	export function periods(milestones: Milestone[]) {
		return STARTS.map((from, i) => {
			const to = STARTS[i + 1] ?? Infinity;
			const inside = milestones.filter(({ year }) => year >= from && year < to);
			return {
				from,
				name:
					to === Infinity
						? m.spread_period_last({ from: String(from) })
						: m.spread_period({ from: String(from || inside[0]?.year), to: String(to) }),
				first: milestones.indexOf(inside[0]),
				milestones: inside
			};
		}).filter((period) => period.milestones.length);
	}
</script>

<script lang="ts">
	import { cubicInOut } from 'svelte/easing';
	import { prefersReducedMotion, Tween } from 'svelte/motion';
	import Icon from '#lib/Icon.svelte';
	import map from '#lib/map.json';
	import { m } from '#lib/paraglide/messages.js';
	import { project } from '#lib/project.ts';

	/** `step` is the place in the list of the milestone in view. */
	let { milestones, step = $bindable(0) }: { milestones: Milestone[]; step?: number } = $props();

	const SECONDS = 3.5;
	// The least of the map to show, and the room to leave around the places, in map units.
	const CLOSEST = 1500;
	const ROOM = 350;

	const land =
		map.rest +
		Object.values(map.countries)
			.map((c) => c.d)
			.join('');
	const last = $derived(milestones.length - 1);
	const now = $derived(milestones[step]);
	const spots = $derived(
		milestones.map(({ latitude, longitude }) =>
			latitude === null || longitude === null ? null : project(latitude, longitude)
		)
	);
	const spot = $derived(spots[step]);

	/** One dot for each place so far, as its latest milestone left it. */
	const dots = $derived.by(() => {
		const byPlace = new Map<string, { key: string; x: number; y: number; faded: boolean }>();
		milestones.slice(0, step + 1).forEach(({ faded }, i) => {
			const at = spots[i];
			if (!at) return;
			const key = `${at.x} ${at.y}`;
			byPlace.set(key, { key, ...at, faded });
		});
		return [...byPlace.values()];
	});

	/** Just enough of the map to hold every place so far, so that it widens as the story does. */
	const target = $derived.by(() => {
		if (!spot) return map.world;
		const xs = dots.map((dot) => dot.x);
		const ys = dots.map((dot) => dot.y);
		const [left, right] = [Math.min(...xs) - ROOM, Math.max(...xs) + ROOM];
		const [top, bottom] = [Math.min(...ys) - ROOM, Math.max(...ys) + ROOM];
		const width = Math.max(right - left, CLOSEST);
		const height = Math.max(bottom - top, CLOSEST / 2);
		if (width > map.world[2] * 0.7) return map.world;
		return [(left + right - width) / 2, (top + bottom - height) / 2, width, height];
	});
	const view = Tween.of(() => target, {
		duration: () => (prefersReducedMotion.current ? 0 : 1200),
		easing: cubicInOut
	});

	// Map units in one pixel, so the name stays the same size however far the map is zoomed.
	let width = $state(1200);
	let height = $state(567);
	const unit = $derived(Math.max(view.current[2] / width, view.current[3] / height));
	/** Near an edge, the name runs inwards from its dot. */
	const anchor = $derived.by(() => {
		if (!spot) return 'middle';
		const across = 0.5 + (spot.x - target[0] - target[2] / 2) / (unit * width);
		return across < 0.2 ? 'start' : across > 0.8 ? 'end' : 'middle';
	});

	let playing = $state(false);
	$effect(() => {
		if (!playing) return;
		if (step >= last) {
			playing = false;
			return;
		}
		const timer = setTimeout(() => (step += 1), SECONDS * 1000);
		return () => clearTimeout(timer);
	});
	function toggle() {
		if (!playing && step >= last) step = 0;
		playing = !playing;
	}
	function go(to: number) {
		playing = false;
		step = Math.min(Math.max(to, 0), last);
	}

	const jumps = $derived(periods(milestones));
	const period = $derived(jumps.findLast((p) => p.first <= step));
</script>

<div class="card">
	<div class="map" bind:clientWidth={width} bind:clientHeight={height}>
		<svg viewBox={view.current.join(' ')} aria-hidden="true">
			<defs>
				<radialGradient id="glow">
					<stop offset="0" stop-color="var(--gold)" stop-opacity="0.4" />
					<stop offset="1" stop-color="var(--gold)" stop-opacity="0" />
				</radialGradient>
			</defs>
			<path class="land" d={land} />
			{#each dots as dot (dot.key)}
				<circle
					class={['glow', { faded: dot.faded }]}
					cx={dot.x}
					cy={dot.y}
					r={Math.max(160, 14 * unit)}
				/>
			{/each}
			{#each dots as dot (dot.key)}
				<path class="dot" d="M{dot.x} {dot.y}h0" />
				{#if dot.faded}<path class="hole" d="M{dot.x} {dot.y}h0" />{/if}
			{/each}
			{#if spot}
				{#key step}
					<circle class="ripple" cx={spot.x} cy={spot.y} r={26 * unit} />
				{/key}
				<path class="dot now" d="M{spot.x} {spot.y}h0" />
				{#if now.faded}<path class="hole now" d="M{spot.x} {spot.y}h0" />{/if}
				<text
					x={spot.x}
					y={spot.y}
					dy="-1em"
					font-size={15 * unit}
					stroke-width={4 * unit}
					text-anchor={anchor}
				>
					{now.place}
				</text>
			{/if}
		</svg>
	</div>

	<div class="controls">
		<button class="btn btn-solid play" onclick={toggle}>
			<Icon name={playing ? 'pause' : 'play'} />
			{playing ? m.spread_pause() : step >= last ? m.spread_again() : m.spread_play()}
		</button>
		<button
			class="btn"
			aria-label={m.spread_back()}
			disabled={step === 0}
			onclick={() => go(step - 1)}
		>
			<Icon name="previous" />
		</button>
		<button
			class="btn"
			aria-label={m.spread_next()}
			disabled={step === last}
			onclick={() => go(step + 1)}
		>
			<Icon name="next" />
		</button>
		<input
			type="range"
			min="0"
			max={last}
			aria-label={m.spread_time()}
			aria-valuetext="{now.when}, {now.place}"
			value={step}
			oninput={(event) => go(event.currentTarget.valueAsNumber)}
		/>
	</div>
	<div class="periods" role="group" aria-label={m.spread_periods()}>
		{#each jumps as jump (jump.from)}
			<button aria-pressed={jump === period} onclick={() => go(jump.first)}>{jump.name}</button>
		{/each}
	</div>

	<div class="words" aria-live={playing ? 'off' : 'polite'} aria-atomic="true">
		<p class="when">{now.when}</p>
		<div>
			<h2>{now.place}</h2>
			<p>{now.text}</p>
			<p class="small">
				{#each now.sources as source, i (source.key)}{i ? '; ' : ''}<a
						class="source"
						href={source.url}
					>
						{source.publisher}, {source.title}
					</a>{/each}
			</p>
		</div>
	</div>
</div>
<p class="small muted key">
	<span><i></i>{m.spread_key_church()}</span>
	<span><i class="faded"></i>{m.spread_key_faded()}</span>
	<a class="source" href="https://www.naturalearthdata.com/">{m.map_credit()}</a>
</p>

<style>
	.card {
		overflow: hidden;
	}
	.map {
		aspect-ratio: 2.1;
		width: 100%;
		/* Leaves the buttons in view beneath it. */
		max-height: 60vh;
		background: var(--bg);
	}
	svg {
		display: block;
		width: 100%;
		height: 100%;
	}
	svg path {
		vector-effect: non-scaling-stroke;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
	/* Edged in its own colour, so that no borders show. */
	.land {
		fill: var(--border);
		stroke: var(--border);
		stroke-width: 1px;
	}
	.glow {
		fill: url(#glow);
		transition: opacity 1.2s;
		animation: appear 1.2s;
	}
	.glow.faded {
		opacity: 0;
	}
	.dot {
		stroke: var(--bar-strong);
		stroke-width: 8px;
	}
	.hole {
		stroke: var(--bg);
		stroke-width: 4px;
	}
	.dot.now {
		stroke: var(--accent);
		stroke-width: 13px;
	}
	.hole.now {
		stroke-width: 7px;
	}
	.ripple {
		fill: none;
		stroke: var(--accent);
		stroke-width: 2px;
		vector-effect: non-scaling-stroke;
		transform-box: fill-box;
		transform-origin: center;
		opacity: 0;
		animation: ripple 1.6s ease-out;
	}
	@keyframes appear {
		from {
			opacity: 0;
		}
	}
	@keyframes ripple {
		from {
			transform: scale(0.2);
			opacity: 0.9;
		}
		to {
			transform: scale(1);
			opacity: 0;
		}
	}
	text {
		fill: var(--text);
		stroke: var(--bg);
		paint-order: stroke;
		stroke-linejoin: round;
		font-family: var(--font-sans);
		font-weight: 600;
	}
	.words {
		display: grid;
		align-content: start;
		gap: 0.25rem 2rem;
		/* Room for the longest text, so the page below stays where it is. */
		min-height: 17.5rem;
		padding: 1.25rem;
		border-block-start: 1px solid var(--border);
	}
	.when {
		color: var(--hue-ochre);
		font: 600 var(--fs-h2) / 1.2 var(--font-display);
	}
	h2 {
		font-size: var(--fs-h3);
		margin-block-end: 0.35rem;
	}
	.words .small {
		margin-block-start: 0.35rem;
	}
	.controls {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		padding: 1rem 1.25rem;
	}
	.controls .btn:not(.play) {
		width: 44px;
		padding: 0;
		flex: none;
	}
	.btn:disabled {
		opacity: 0.45;
		cursor: default;
	}
	input {
		flex: 1;
		height: 44px;
		margin: 0;
		cursor: pointer;
	}
	.periods {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		padding: 0 1.25rem 1.25rem;
	}
	.periods button {
		min-height: 44px;
		padding: 0.4rem 0.9rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--text);
		font: 600 var(--fs-small) / 1.4 var(--font-sans);
		cursor: pointer;
	}
	.periods button:hover {
		border-color: var(--accent);
	}
	.periods button[aria-pressed='true'] {
		background: var(--accent-soft);
		border-color: var(--bar-strong);
		color: var(--accent);
	}
	.key {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1.5rem;
		max-width: none;
		margin-block-start: 0.75rem;
	}
	i {
		display: inline-block;
		width: 0.7rem;
		height: 0.7rem;
		margin-inline-end: 0.4rem;
		border: 0.35rem solid var(--bar-strong);
		border-radius: 50%;
	}
	i.faded {
		border-width: 2px;
	}
	@media (min-width: 640px) {
		.words {
			grid-template-columns: 13rem 1fr;
			min-height: 12.5rem;
			padding-block: 1.5rem;
		}
	}
	@media (max-width: 639.98px) {
		.map {
			aspect-ratio: 1.25;
		}
		.controls {
			flex-wrap: wrap;
		}
		.play {
			flex: 1;
		}
		input {
			flex: 1 0 100%;
		}
	}
</style>

<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Branch } from '#lib/types.ts';

	/**
	 * The families of churches as lines running through time, each leaving the one it grew out of.
	 * The page's list says the same in words, so the drawing is one picture to a screen reader.
	 */
	let { branches }: { branches: Branch[] } = $props();

	const ROW = 38;
	const TOP = 44;
	const NOW = 2026;
	const LEFT = 16;
	const END = 920;
	const WIDTH = 940;
	// Most families began after 1500, so those centuries get most of the room.
	const SCALE = [
		[33, 0],
		[500, 0.17],
		[1000, 0.25],
		[1450, 0.35],
		[1700, 0.66],
		[NOW, 1]
	];
	const YEARS = [100, 500, 1000, 1500, 1600, 1700, 1800, 1900, 2000];

	function x(year: number) {
		const i = Math.max(
			1,
			SCALE.findIndex(([to]) => year <= to)
		);
		const [[from, low], [to, high]] = [SCALE[i - 1], SCALE[i]];
		return LEFT + (END - LEFT) * (low + ((high - low) * (year - from)) / (to - from));
	}

	// The youngest child sits closest to its parent, so that no line has to cross another.
	function order(parent: string | null): Branch[] {
		return branches
			.filter((b) => b.parent === parent)
			.toSorted((a, b) => (parent ? b.year - a.year : a.year - b.year))
			.flatMap((b) => [b, ...order(b.key)]);
	}
	const rows = $derived(order(null));
	const y = $derived(new Map(rows.map((b, i) => [b.key, TOP + ROW * i + ROW / 2])));
	const height = $derived(TOP + ROW * rows.length + 8);

	/** The first church has no line of its own once it has parted into others. */
	function end(branch: Branch) {
		const children = branches.filter((b) => b.parent === branch.key);
		return branch.parent || !children.length ? NOW : Math.max(...children.map((b) => b.year));
	}
</script>

<p class="small muted hint">{m.tree_scroll()}</p>
<!-- svelte-ignore a11y_no_noninteractive_tabindex (so that the keyboard can move it sideways) -->
<div class="card" role="region" aria-label={m.tree_title()} tabindex="0" data-chart>
	<svg viewBox="0 0 {WIDTH} {height}" width={WIDTH} {height} role="img" aria-label={m.tree_label()}>
		{#each YEARS as year (year)}
			<line class="year" x1={x(year)} x2={x(year)} y1={TOP - 12} y2={height} />
			<text class="date" x={x(year)} y={TOP - 20} text-anchor="middle">{year}</text>
		{/each}
		{#each rows as branch (branch.key)}
			{const from = $derived(x(branch.year))}
			{const at = $derived(y.get(branch.key) ?? 0)}
			{const parent = $derived(branch.parent ? y.get(branch.parent) : undefined)}
			{#each Object.entries(branch.joins) as [key, year] (key)}
				<line class="join" x1={x(year)} x2={x(year)} y1={y.get(key)} y2={at} />
				<circle class="dot" cx={x(year)} cy={at} r="3.5" />
			{/each}
			<path class="line" d="M{from} {parent ?? at} V{at} H{x(end(branch))}" />
			<circle class="dot" cx={from} cy={at} r="4.5" />
		{/each}
		{#each rows as { key, name, year } (key)}
			<text class="name" x={x(year) + 8} y={(y.get(key) ?? 0) - 8}>{name}</text>
		{/each}
	</svg>
</div>

<style>
	div {
		overflow-x: auto;
		padding: 1rem;
	}
	svg {
		display: block;
		margin-inline: auto;
		/* Time runs from left to right in the drawing, whichever way the page reads. */
		direction: ltr;
	}
	.hint {
		margin-block-end: 0.5rem;
	}
	@media (min-width: 1016px) {
		.hint {
			display: none;
		}
	}
	.year {
		stroke: var(--border);
	}
	text {
		fill: var(--text);
		font-size: 15px;
		font-weight: 500;
	}
	/* A clear edge, so that a line behind a name does not strike through it. */
	.name {
		stroke: var(--surface);
		stroke-width: 5;
		paint-order: stroke;
	}
	.date {
		fill: var(--muted);
		font-size: 13px;
		font-weight: 400;
	}
	.line {
		fill: none;
		stroke: var(--bar-strong);
		stroke-width: 2.5;
		stroke-linejoin: round;
	}
	.join {
		stroke: var(--gold);
		stroke-width: 2;
		stroke-dasharray: 4 4;
	}
	.dot {
		fill: var(--surface);
		stroke: var(--bar-strong);
		stroke-width: 2.5;
	}
</style>

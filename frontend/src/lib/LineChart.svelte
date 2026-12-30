<script lang="ts">
	import { plan, type ChartLine } from '#lib/chart.ts';

	/** Lines over time. The page must also give the figures in words or in a table. */
	let {
		lines,
		show,
		lifted = false,
		label,
		tall = false
	}: {
		lines: ChartLine[];
		show: (value: number | null) => string;
		lifted?: boolean;
		/** What it shows, for someone who can't see it. */
		label: string;
		tall?: boolean;
	} = $props();

	// The width before the browser has measured it.
	let width = $state(560);
	const height = $derived(tall ? 380 : 240);
	const room = $derived({ width, height, start: 44, end: 52, top: 12, bottom: 28 });
	const chart = $derived(plan(lines, room, lifted));

	let year = $state<number>();
	function point(event: PointerEvent) {
		const box = (event.currentTarget as Element).getBoundingClientRect();
		const at = ((event.clientX - box.left) / box.width) * width;
		const { x, years } = chart;
		year = years.reduce((a, b) => (Math.abs(x(b) - at) < Math.abs(x(a) - at) ? b : a));
	}
	const read = $derived(
		year === undefined
			? []
			: chart.lines.flatMap((line) => {
					const found = line.points.find((p) => p.year === year);
					return found ? { ...line, found } : [];
				})
	);
</script>

{#if lines.length > 1}
	<ul class="key small">
		{#each lines as line (line.color)}
			<li><i data-chart style:background="var(--line-{line.color})"></i>{line.name}</li>
		{/each}
	</ul>
{/if}
<!-- The pointer only repeats what the page also gives another way. -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<div
	class="plot"
	bind:clientWidth={width}
	onpointermove={point}
	onpointerleave={() => (year = undefined)}
>
	<svg viewBox="0 0 {width} {height}" role="img" aria-label={label}>
		{#each chart.marks as { value, y } (value)}
			<line class="grid" x1={room.start} x2={chart.right} y1={y} y2={y} />
			<text class="side" x={room.start - 8} y={y + 4}>{show(value)}</text>
		{/each}
		{#each chart.shown as { year: at, x } (at)}
			<text class="foot" {x} y={height - 6}>{at}</text>
		{/each}
		{#if year !== undefined}
			<line class="at" x1={chart.x(year)} x2={chart.x(year)} y1={room.top} y2={chart.foot} />
		{/if}
		{#each chart.lines as line (line.color)}
			<g data-chart style:--ink="var(--line-{line.color})">
				<path d={line.path} />
				{#if line.ahead}<path class="ahead" d={line.ahead} />{/if}
				{#each line.dots as dot (dot.year)}
					<circle cx={chart.x(dot.year)} cy={chart.y(dot.value)} r="4" />
				{/each}
			</g>
			<text class="end" x={chart.right + 8} y={line.end.y + 4}>{show(line.end.point.value)}</text>
		{/each}
	</svg>
	{#if year !== undefined && read.length}
		<div
			class={['tip small', { left: chart.x(year) > width / 2 }]}
			style:inset-inline-start="{chart.x(year)}px"
		>
			<b>{year}</b>
			{#each read as line (line.color)}
				<span><i data-chart style:background="var(--line-{line.color})"></i>{line.name}</span>
				<b>{show(line.found.value)}</b>
			{/each}
		</div>
	{/if}
</div>

<style>
	.key {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1.25rem;
		margin-block-end: 0.75rem;
	}
	.key li,
	.tip span {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}
	i {
		flex: none;
		width: 1rem;
		height: 3px;
		border-radius: 2px;
	}
	.plot {
		position: relative;
		margin-block-end: 0.75rem;
		/* A chart reads from left to right in every language. */
		direction: ltr;
		touch-action: pan-y;
	}
	svg {
		display: block;
		width: 100%;
	}
	text {
		fill: var(--muted);
		font: 400 12px var(--font-sans);
		font-variant-numeric: tabular-nums;
	}
	.side {
		text-anchor: end;
	}
	.foot {
		text-anchor: middle;
	}
	.end {
		fill: var(--text);
		font-weight: 600;
	}
	.grid {
		stroke: var(--border);
	}
	.at {
		stroke: var(--border-strong);
	}
	path {
		fill: none;
		stroke: var(--ink);
		stroke-width: 2;
		stroke-linejoin: round;
		stroke-linecap: round;
	}
	.ahead {
		stroke-dasharray: 2 6;
	}
	circle {
		fill: var(--ink);
		stroke: var(--surface);
		stroke-width: 2;
	}
	.tip {
		position: absolute;
		top: 0;
		display: grid;
		grid-template-columns: auto auto;
		gap: 0.1rem 0.9rem;
		width: max-content;
		max-width: 16rem;
		margin-inline-start: 0.75rem;
		padding: 0.5rem 0.75rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		background: var(--surface);
		box-shadow: var(--shadow-popover);
		pointer-events: none;
	}
	.tip.left {
		translate: calc(-100% - 1.5rem);
	}
	.tip > b:first-child {
		grid-column: 1 / -1;
	}
	.tip > b {
		text-align: end;
	}
	.tip > b:first-child {
		text-align: start;
	}
</style>

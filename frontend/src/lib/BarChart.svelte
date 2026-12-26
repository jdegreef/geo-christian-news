<script lang="ts">
	import { getLocale } from '#lib/paraglide/runtime.js';
	import type { GuideChart } from '#lib/types.ts';

	/** Quiet bars, each with its figure written beside it. A fall runs back from the line. */
	let { chart }: { chart: GuideChart } = $props();

	const values = $derived(chart.rows.map((row) => row.value));
	const lowest = $derived(Math.min(0, ...values));
	const range = $derived(Math.max(0, ...values) - lowest);
	const percent = (value: number) => `${(value / range) * 100}%`;

	const number = new Intl.NumberFormat(getLocale());
	const written = (value: number) => {
		const figure = number.format(value).replace('-', '\u2212');
		return chart.unit === '%' ? `${figure}%` : `${figure} ${chart.unit}`;
	};
</script>

<ul>
	{#each chart.rows as { label, value } (label)}
		<li>
			<span>{label}</span>
			<b>{written(value)}</b>
			<div aria-hidden="true">
				<i
					data-chart
					class={{ fall: value < 0 }}
					style:margin-inline-start={percent(Math.min(value, 0) - lowest)}
					style:width={percent(Math.abs(value))}
				></i>
			</div>
		</li>
	{/each}
</ul>

<style>
	li {
		display: grid;
		grid-template-columns: 1fr auto;
		column-gap: 1rem;
		padding-block: 0.45rem;
		font-size: var(--fs-small);
		line-height: 1.4;
	}
	b {
		font-variant-numeric: tabular-nums;
	}
	div {
		grid-column: 1 / -1;
		margin-block-start: 0.3rem;
	}
	i {
		display: block;
		height: 10px;
		border-radius: 3px;
		background: var(--bar-strong);
	}
	.fall {
		background: var(--border-strong);
	}
</style>

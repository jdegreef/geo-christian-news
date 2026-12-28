<script lang="ts">
	import type { Hundred } from '#lib/types.ts';

	/** 100 people in groups: one row for each, with every person drawn. */
	let { groups }: { groups: Hundred['groups'] } = $props();
</script>

<ul>
	{#each groups as { n, label } (label)}
		<li>
			<p><b>{n}</b> {label}</p>
			<div aria-hidden="true">
				{#each { length: n }, i (i)}
					<svg viewBox="0 0 14 26" data-chart>
						<circle cx="7" cy="5" r="4" />
						<path d="M1 25v-8a6 6 0 0 1 12 0v8z" />
					</svg>
				{/each}
			</div>
		</li>
	{/each}
</ul>

<style>
	li {
		padding-block: 0.8rem;
		border-block-start: 1px solid var(--border);
	}
	p {
		line-height: 1.4;
	}
	b {
		margin-inline-end: 0.2rem;
		font: 600 1.5rem / 1.1 var(--font-display);
		font-variant-numeric: tabular-nums;
	}
	div {
		display: flex;
		flex-wrap: wrap;
		gap: 5px 4px;
		margin-block-start: 0.45rem;
	}
	svg {
		width: 12px;
		height: 22px;
		fill: var(--bar-strong);
	}
</style>

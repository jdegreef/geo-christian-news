<script lang="ts">
	import { hasSection } from '#lib/languages.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	/** One measure for a few places, the largest first. */
	let {
		rows,
		show,
		current
	}: {
		rows: { slug: string; name: string; value: number | null; has_page?: boolean; note?: string }[];
		show: (value: number | null) => string;
		/** The one the page is about. */
		current?: string;
	} = $props();
	const most = $derived(Math.max(...rows.map((row) => row.value ?? 0)) || 1);
	const links = $derived(hasSection('/countries', getLocale()));
</script>

<ul>
	{#each rows as row (row.slug)}
		<li class={{ on: row.slug === current, world: row.slug === 'world' }}>
			<span>
				{#if row.has_page && links && row.slug !== current}
					<a href={localizeHref(`/countries/${row.slug}`)}>{row.name}</a>
				{:else}{row.name}{/if}
			</span>
			<b>
				{show(row.value)}{#if row.note}<small>{row.note}</small>{/if}
			</b>
			<div aria-hidden="true">
				<i data-chart style:width="{((row.value ?? 0) / most) * 100}%"></i>
			</div>
		</li>
	{/each}
</ul>

<style>
	li {
		display: grid;
		grid-template-columns: 1fr auto;
		column-gap: 1rem;
		padding-block: 0.4rem;
		font-size: var(--fs-small);
		line-height: 1.4;
	}
	b {
		font-weight: 600;
		font-variant-numeric: tabular-nums;
	}
	small {
		margin-inline-start: 0.4rem;
		color: var(--muted);
		font-size: var(--fs-eyebrow);
		font-weight: 400;
	}
	.on span {
		font-weight: 700;
	}
	div {
		grid-column: 1 / -1;
		margin-block-start: 0.3rem;
	}
	i {
		display: block;
		min-width: 2px;
		height: 10px;
		border-radius: 0 4px 4px 0;
		background: var(--bar);
	}
	.on i {
		background: var(--bar-strong);
	}
	.world i {
		background: var(--line-0);
	}
</style>

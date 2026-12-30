<script lang="ts">
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { CountryCharts } from '#lib/types.ts';

	/** Everyone by age, men on one side and women on the other, the oldest at the top. */
	let { ages }: { ages: NonNullable<CountryCharts['ages']> } = $props();

	const groups = $derived(
		ages.men
			.map((men, i) => ({
				age: i === ages.men.length - 1 ? `${i * 5}+` : `${i * 5}–${i * 5 + 4}`,
				men,
				women: ages.women[i],
				world: { men: ages.world.men[i], women: ages.world.women[i] }
			}))
			.reverse()
	);
	const most = $derived(
		Math.max(...ages.men, ...ages.women, ...ages.world.men, ...ages.world.women)
	);
</script>

<div class="ages" aria-hidden="true">
	<b>{m.charts_men()}</b><span></span><b>{m.charts_women()}</b>
	{#each groups as group (group.age)}
		<div class="men">
			<i data-chart style:width="{(group.men / most) * 100}%"></i>
			<u data-chart style:inset-inline-end="{(group.world.men / most) * 100}%"></u>
		</div>
		<span>{group.age}</span>
		<div>
			<i data-chart style:width="{(group.women / most) * 100}%"></i>
			<u data-chart style:inset-inline-start="{(group.world.women / most) * 100}%"></u>
		</div>
	{/each}
</div>
<p class="small muted"><u data-chart class="key"></u>{m.charts_ages_world()}</p>
<details>
	<summary class="small">{m.see_compare()}</summary>
	<table class="small">
		<thead>
			<tr>
				<th scope="col">{m.charts_age()}</th>
				<th scope="col">{m.charts_men()}</th>
				<th scope="col">{m.charts_women()}</th>
			</tr>
		</thead>
		<tbody>
			{#each groups as { age, men, women } (age)}
				<tr>
					<th scope="row">{age}</th>
					<td>{percent(men)}</td>
					<td>{percent(women)}</td>
				</tr>
			{/each}
		</tbody>
	</table>
</details>

<style>
	.ages {
		display: grid;
		grid-template-columns: 1fr 3rem 1fr;
		row-gap: 2px;
		align-items: center;
		margin-block: 1rem 0.75rem;
		font-size: 0.75rem;
		line-height: 1;
		color: var(--muted);
		text-align: center;
	}
	b {
		padding-block-end: 0.4rem;
		font-size: var(--fs-small);
		font-weight: 600;
	}
	.ages div {
		position: relative;
		display: flex;
		height: 13px;
	}
	.men {
		justify-content: end;
	}
	i {
		background: var(--bar-strong);
		border-start-end-radius: 3px;
		border-end-end-radius: 3px;
	}
	.men i {
		border-radius: 0;
		border-start-start-radius: 3px;
		border-end-start-radius: 3px;
		background: var(--bar);
	}
	u {
		position: absolute;
		inset-block: -1px;
		width: 2px;
		background: var(--text);
	}
	.key {
		position: static;
		display: inline-block;
		height: 0.9rem;
		margin-inline-end: 0.5rem;
		vertical-align: -0.1rem;
	}
	summary {
		padding-block: 0.6rem;
		cursor: pointer;
	}
	table {
		width: 100%;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}
	th,
	td {
		padding-block: 0.25rem;
		border-block-end: 1px solid var(--border);
		text-align: end;
	}
	th:first-child {
		text-align: start;
	}
</style>

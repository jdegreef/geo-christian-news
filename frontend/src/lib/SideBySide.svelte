<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import Linked from '#lib/Linked.svelte';
	import type { numbered } from '#lib/references.ts';
	import type { GuideTable } from '#lib/types.ts';

	/**
	 * Things set side by side: a table where there is room, and on a phone one block for each
	 * row, with every answer under its own heading. The roles keep it a table for screen
	 * readers when the blocks take over.
	 */
	let {
		table,
		title,
		references
	}: { table: GuideTable; title: string; references: ReturnType<typeof numbered> } = $props();
</script>

<!-- svelte-ignore a11y_no_redundant_roles -->
<table role="table" aria-label={title}>
	<thead role="rowgroup">
		<tr role="row">
			<td role="cell"></td>
			{#each table.columns as column (column)}<th role="columnheader" scope="col">
					{column}
				</th>{/each}
		</tr>
	</thead>
	<tbody role="rowgroup">
		{#each table.rows as { name, cells } (name)}
			<tr role="row">
				<th role="rowheader" scope="row">{name}</th>
				{#each cells as cell, i (i)}
					<td role="cell">
						<b class="column" aria-hidden="true">{table.columns[i]}</b>
						<Linked words={cell.text} /><Cite sources={cell.sources} {references} />
					</td>
				{/each}
			</tr>
		{/each}
	</tbody>
</table>

<style>
	table {
		width: 100%;
		margin-block-start: 1.5rem;
		border-collapse: collapse;
		font-size: var(--fs-small);
		line-height: 1.55;
		text-align: start;
	}
	th {
		font-weight: 600;
		text-align: start;
	}
	@media (max-width: 699px) {
		table,
		tbody,
		tr,
		th,
		td {
			display: block;
		}
		thead {
			position: absolute;
			width: 1px;
			height: 1px;
			overflow: hidden;
			clip-path: inset(50%);
		}
		tr {
			padding-block: 1.1rem;
			border-block-end: 1px solid var(--border);
		}
		tbody th {
			font-size: var(--fs-h3);
		}
		td {
			margin-block-start: 0.7rem;
			font-size: 1rem;
		}
		.column {
			display: block;
			color: var(--muted);
			font-size: var(--fs-small);
		}
	}
	@media (min-width: 700px) {
		table {
			table-layout: fixed;
		}
		thead > tr > :first-child {
			width: 17%;
		}
		th,
		td {
			padding-block: 0.8rem;
			padding-inline-end: 0.9rem;
			border-block-end: 1px solid var(--border);
			vertical-align: top;
		}
		.column {
			display: none;
		}
	}
</style>

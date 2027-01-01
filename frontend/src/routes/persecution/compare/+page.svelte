<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import Parts from '#lib/persecution/Parts.svelte';
	import { GOVERNMENT } from '#lib/freedom.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const pair = $derived(data.pair);
	const withParts = $derived(pair.flatMap(({ name, parts }) => (parts ? [{ name, parts }] : [])));
	const names = $derived(data.names.toSorted((x, y) => x.name.localeCompare(y.name)));
</script>

<PageHead title={m.persecution_compare()} listed={false} />

<div class="section col">
	<p class="eyebrow">
		<a href={localizeHref('/persecution/countries')}>{m.persecution_countries_title()}</a>
	</p>
	<h1>{m.persecution_compare()}</h1>
	<p class="muted intro">{m.persecution_compare_intro()}</p>
	<form data-sveltekit-noscroll data-sveltekit-keepfocus>
		{#each ['a', 'b'] as which, i (which)}
			<label>
				{i ? m.persecution_second() : m.persecution_first()}
				<select
					name={which}
					value={pair[i].slug}
					onchange={(event) => event.currentTarget.form?.requestSubmit()}
				>
					{#each names as { slug, name } (slug)}<option value={slug}>{name}</option>{/each}
				</select>
			</label>
		{/each}
		<button class="btn">{m.persecution_compare_go()}</button>
	</form>
	<table>
		<thead>
			<tr>
				<td></td>
				{#each pair as { slug, name } (slug)}
					<th scope="col">
						<a href={localizeHref(`/persecution/countries/${slug}`)}>{name}</a>
					</th>
				{/each}
			</tr>
		</thead>
		<tbody>
			<tr>
				<th scope="row">{m.persecution_place({ year: String(pair[0].year) })}</th>
				{#each pair as { slug, rank } (slug)}<td>{rank}</td>{/each}
			</tr>
			<tr>
				<th scope="row">{m.persecution_col_score()}</th>
				{#each pair as { slug, score } (slug)}<td>{m.persecution_score({ n: score })}</td>{/each}
			</tr>
			<tr>
				<th scope="row">{m.persecution_col_government()}</th>
				{#each pair as { slug, government } (slug)}
					<td>{government === null ? m.persecution_no_page() : GOVERNMENT[government]()}</td>
				{/each}
			</tr>
			<!-- We name causes for some countries only, and an empty cell would say there are none. -->
			{#if pair.every(({ causes }) => causes.length)}
				<tr>
					<th scope="row">{m.persecution_behind_it()}</th>
					{#each pair as { slug, causes } (slug)}<td>{causes.join('; ')}</td>{/each}
				</tr>
			{/if}
		</tbody>
	</table>
	{#if withParts.length === 2}
		<h2>{m.persecution_parts()}</h2>
		<p class="muted intro">{m.persecution_parts_note()}</p>
		<Parts countries={withParts} />
	{/if}
	<div class="source-line">
		<SourceLine sources={[pair[0].source, pair[0].parts_source, pair[0].freedom_source]} />
	</div>
</div>

<style>
	.intro {
		margin-block: 0.75rem 1.5rem;
	}
	form {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		gap: 1rem;
		margin-block-end: 2rem;
	}
	label {
		display: grid;
		gap: 0.3rem;
		font-size: var(--fs-small);
		font-weight: 600;
	}
	select {
		min-height: 44px;
		padding-inline: 0.75rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font: inherit;
		font-size: 1rem;
	}
	table {
		width: 100%;
		max-width: 56rem;
		border-collapse: collapse;
		table-layout: fixed;
	}
	th,
	td {
		padding: 0.75rem 0;
		padding-inline-end: 1rem;
		border-block-end: 1px solid var(--border);
		text-align: start;
		vertical-align: top;
	}
	tbody th {
		color: var(--muted);
		font-size: var(--fs-small);
		font-weight: 600;
	}
	thead th {
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	h2 {
		margin-block: 2.5rem 0;
	}
	.source-line {
		margin-block-start: 1.75rem;
	}
</style>

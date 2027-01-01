<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import PressureMap from '#lib/persecution/PressureMap.svelte';
	import { GOVERNMENT } from '#lib/freedom.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const places = $derived(data.places);

	/** So that "Cote d'Ivoire" finds Côte d’Ivoire. */
	const plain = (name: string) =>
		name
			.normalize('NFD')
			.replace(/[\u0300-\u036f]/g, '')
			.replace(/’/g, "'")
			.toLowerCase();
	let wanted = $state('');
	const found = $derived(
		places.countries.filter(({ name }) => plain(name).includes(plain(wanted.trim())))
	);
	const page = (slug: string) => localizeHref(`/persecution/countries/${slug}`);
</script>

<PageHead
	title={m.persecution_countries_title()}
	description={m.persecution_countries_intro()}
	listed={data.finished}
/>

<div class="section col">
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{m.persecution_countries_title()}</h1>
	<p class="intro muted">{m.persecution_countries_intro()}</p>
	<PressureMap countries={places.countries} />
	<p>
		{m.persecution_two({ year: String(places.year), pew: String(places.freedom_year) })}
	</p>

	<div class="find">
		<label for="find">{m.persecution_find()}</label>
		<input id="find" type="search" bind:value={wanted} autocomplete="off" />
		<p class="small muted" role="status">
			{wanted.trim() ? m.persecution_found({ n: found.length }) : ''}
		</p>
	</div>
	{#if found.length}
		<table>
			<thead>
				<tr>
					<th scope="col"><span class="unseen">{m.persecution_col_rank()}</span></th>
					<th scope="col">{m.persecution_col_country()}</th>
					<th scope="col">{m.persecution_col_score()}</th>
					<th scope="col">{m.persecution_col_government()}</th>
				</tr>
			</thead>
			<tbody>
				{#each found as { slug, rank, name, score, government } (slug)}
					<tr>
						<td class="muted">{rank}</td>
						<th scope="row"><a href={page(slug)}>{name}</a></th>
						<td class="score">
							<b>{score}</b>
							<span data-chart class="bar"><span style:width="{score}%"></span></span>
						</td>
						<td class={{ muted: government === null }}>
							{government === null ? m.persecution_no_page() : GOVERNMENT[government]()}
						</td>
					</tr>
				{/each}
			</tbody>
		</table>
	{:else}
		<p>{m.persecution_found_none()}</p>
	{/if}
	<SourceLine sources={[places.source, places.freedom_source]} />
</div>

<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.persecution_causes()}</h2>
				<p class="muted">{m.persecution_causes_note()}</p>
			</div>
		</div>
		<ul class="causes">
			{#each places.causes as { title, text, sources, countries } (title)}
				<li>
					<h3>{title}</h3>
					<p>{text}</p>
					<p class="small names">
						{#each countries as { slug, name }, i (slug)}{i ? ', ' : ''}<a href={page(slug)}>
								{name}
							</a>{/each}
					</p>
					<SourceLine {sources} />
				</li>
			{/each}
		</ul>
	</div>
</section>

<style>
	.intro {
		margin-block: 0.75rem 0;
	}
	.find {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem 1rem;
		margin-block: 2rem 1rem;
	}
	label {
		font-weight: 600;
	}
	input {
		min-height: 44px;
		width: min(18rem, 100%);
		padding-inline: 0.9rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font: inherit;
	}
	table {
		width: 100%;
		margin-block-end: 1.5rem;
		border-collapse: collapse;
	}
	th,
	td {
		padding: 0.6rem 1rem 0.6rem 0;
		padding-inline: 0 1rem;
		border-block-end: 1px solid var(--border);
		text-align: start;
	}
	thead th {
		font-size: var(--fs-small);
		vertical-align: bottom;
	}
	tbody th {
		font-weight: 600;
	}
	.score {
		white-space: nowrap;
	}
	.score b {
		display: inline-block;
		width: 2.25rem;
	}
	.bar {
		display: inline-block;
		width: clamp(3rem, 16vw, 14rem);
		height: 0.55rem;
		border-radius: var(--radius-pill);
		background: var(--surface-2);
		overflow: hidden;
	}
	.bar span {
		display: block;
		height: 100%;
		background: var(--bar-strong);
	}
	@media (max-width: 599.98px) {
		.bar {
			display: none;
		}
		th,
		td {
			padding-inline-end: 0.5rem;
			font-size: var(--fs-small);
		}
	}
	.causes {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(20rem, 100%), 1fr));
		gap: 2.25rem 2.5rem;
	}
	.causes h3 {
		margin-block-end: 0.4rem;
	}
	.names {
		margin-block: 0.6rem;
	}
</style>

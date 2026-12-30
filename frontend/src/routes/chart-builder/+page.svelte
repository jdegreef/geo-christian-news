<script lang="ts">
	import { tick } from 'svelte';
	import { afterNavigate, goto } from '$app/navigation';
	import { navigating } from '$app/state';
	import ChartView from '#lib/ChartView.svelte';
	import CopyButton from '#lib/CopyButton.svelte';
	import CountryPicker from '#lib/CountryPicker.svelte';
	import DownloadButton from '#lib/DownloadButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { chartHref, choiceParams, MOST, type Choice } from '#lib/builder.ts';
	import { drawn } from '#lib/drawn.ts';
	import { embedCode } from '#lib/embeds.ts';
	import { MEASURES } from '#lib/measures.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_URL } from '#lib/site.ts';
	import { chartPicture } from '#lib/slides/chart-picture.ts';

	let { data } = $props();
	const chart = $derived(drawn(data.choice, data.chart));

	// What the form shows. The address follows it, and the chart follows the address.
	// svelte-ignore state_referenced_locally
	let form = $state<Choice>({ ...data.choice });
	afterNavigate(() => (form = { ...data.choice }));
	let full = $state(false);

	const show = () => goto(chartHref(form), { replace: true, reset: false });
	async function choose() {
		// The boxes give their countries in the list's order. Keep the reader's own, so that a new
		// line comes last and takes no other line's colour.
		const before = data.choice.places;
		const places = [
			...before.filter((slug) => form.places.includes(slug)),
			...form.places.filter((slug) => !before.includes(slug))
		];
		full = places.length > MOST;
		// The box must first show its tick, or taking the country away again leaves it ticked.
		await tick();
		form.places = places.slice(0, MOST);
		show();
	}

	const years = $derived(
		[...new Set(chart.lines.flatMap((line) => line.points.map((p) => p.year)))].sort(
			(a, b) => b - a
		)
	);
	const names = $derived(data.regions.flatMap((region) => region.countries));
	const code = $derived(
		embedCode('chart', `/embed/chart?${choiceParams(data.choice)}`, chart.title)
	);
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.builder_title()} description={m.builder_intro()} listed={false} />
<div class="section col">
	<h1>{m.builder_title()}</h1>
	<p class="muted intro">{m.builder_intro()}</p>

	<div class="two">
		<!-- A plain form, so it works before scripts load and without them. -->
		<form action={localizeHref('/chart-builder')}>
			<label for="measure">{m.choose_measure()}</label>
			<select id="measure" name="m" class="field" bind:value={form.measure} onchange={show}>
				{#each data.chart.measures as key (key)}
					<option value={key}>{MEASURES[key].name()}</option>
				{/each}
			</select>
			<fieldset>
				<legend>{m.builder_view()}</legend>
				<label>
					<input type="radio" name="view" value="now" bind:group={form.view} onchange={show} />
					{m.builder_now()}
				</label>
				<label>
					<input
						type="radio"
						name="view"
						value="time"
						disabled={!chart.canTime}
						bind:group={form.view}
						onchange={show}
					/>
					{m.builder_time()}
				</label>
			</fieldset>
			<fieldset>
				<legend>{m.builder_countries({ n: MOST })}</legend>
				<p class="small" role="status">{full ? m.builder_full({ n: MOST }) : ''}</p>
				{#if form.places.length}
					<ul class="chosen small">
						{#each form.places as slug (slug)}
							{const name = $derived(names.find((c) => c.slug === slug)?.name ?? slug)}
							<li>
								{name}
								<button
									type="button"
									aria-label={m.churchmap_remove({ name })}
									onclick={() => {
										form.places = form.places.filter((s) => s !== slug);
										choose();
									}}
								>
									×
								</button>
							</li>
						{/each}
					</ul>
				{/if}
				<label>
					<input type="checkbox" name="world" value="1" bind:checked={form.world} onchange={show} />
					{m.builder_world()}
				</label>
				<CountryPicker regions={data.regions} bind:chosen={form.places} onchange={choose} />
			</fieldset>
			<noscript><button class="btn btn-solid">{m.builder_show()}</button></noscript>
		</form>

		<section class={{ stale: navigating.to?.route.id === '/chart-builder' }}>
			<div class="card">
				<h2>{chart.title}</h2>
				{#if chart.lines.length}
					<ChartView choice={data.choice} chart={data.chart} />
				{:else}
					<p class="muted">{m.builder_empty()}</p>
				{/if}
				{#if data.chart.missing.length}
					<p class="small">{m.builder_missing({ names: data.chart.missing.join(', ') })}</p>
				{/if}
				{#if !chart.canTime && chart.lines.length}<p class="small">{m.builder_one_year()}</p>{/if}
				{#if chart.note}<p class="small">{chart.note}</p>{/if}
				<SourceLine sources={data.chart.sources} />
			</div>

			{#if chart.lines.length}
				<div class="actions">
					<DownloadButton
						label={m.download_picture()}
						file="chart.png"
						make={() => chartPicture(chart, data.chart.sources)}
					/>
					<CopyButton text={SITE_URL + chartHref(data.choice)} label={m.builder_link()} />
					{#if chart.open}
						<a
							class="btn"
							href={chartHref(data.choice, '/chart-builder/numbers.csv')}
							download
							data-sveltekit-reload
						>
							{m.builder_csv()}
						</a>
					{/if}
				</div>
				<p class="small muted">{m.sources_note()}</p>

				<details>
					<summary>{m.see_compare()}</summary>
					<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
					<div class="scroll" tabindex="0" role="region" aria-label={chart.title}>
						<table class="small">
							<thead>
								<tr>
									<th scope="col">{m.builder_year()}</th>
									{#each chart.lines as line (line.color)}<th scope="col">{line.name}</th>{/each}
								</tr>
							</thead>
							<tbody>
								{#each years as year (year)}
									<tr>
										<th scope="row">{year}</th>
										{#each chart.lines as line (line.color)}
											{const point = $derived(line.points.find((p) => p.year === year))}
											<td>
												{#if point}{chart.show(point.value)}{:else}<span class="unseen">
														{m.builder_no_figure()}
													</span>{/if}
											</td>
										{/each}
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				</details>
				<details>
					<summary>{m.builder_embed()}</summary>
					<label>
						<span class="unseen">{m.charts_code()}</span>
						<textarea class="field small" readonly rows="5" value={code}></textarea>
					</label>
					<CopyButton text={code} label={m.charts_copy()} />
					<p class="small muted">{m.charts_terms()}</p>
				</details>
			{/if}
		</section>
	</div>
</div>

<style>
	.intro {
		margin-block: 0.5rem 2rem;
	}
	.two {
		display: grid;
		gap: 2rem 3rem;
	}
	/* The chart first on a phone: it is the answer, and the choices are under it. */
	.two > section {
		order: -1;
		min-width: 0;
	}
	.two > form {
		min-width: 0;
	}
	.card {
		padding: clamp(1.1rem, 2.5vw, 2rem);
	}
	h2 {
		margin-block-end: 1rem;
	}
	.card p {
		margin-block-start: 0.75rem;
	}
	.stale {
		opacity: 0.6;
	}
	form > label,
	legend {
		padding: 0;
		font-size: var(--fs-small);
		font-weight: 600;
	}
	select {
		display: block;
		width: 100%;
		margin-block-start: 0.35rem;
	}
	fieldset {
		min-width: 0;
		margin: 1.5rem 0 0;
		padding: 0;
		border: 0;
	}
	fieldset > label {
		display: flex;
		align-items: center;
		gap: 0.6rem;
		min-height: 44px;
		cursor: pointer;
	}
	fieldset > label input {
		width: 1.15rem;
		height: 1.15rem;
	}
	.chosen {
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem;
		margin-block: 0.5rem;
	}
	.chosen li {
		display: flex;
		align-items: center;
		padding-inline-start: 0.8rem;
		border-radius: var(--radius-pill);
		background: var(--accent-soft);
	}
	.chosen button {
		min-width: 44px;
		min-height: 44px;
		border: 0;
		background: none;
		color: inherit;
		font-size: 1.1rem;
		cursor: pointer;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block: 1.25rem;
	}
	details {
		margin-block-start: 1rem;
		border-block-start: 1px solid var(--border);
	}
	summary {
		padding-block: 0.8rem;
		font-weight: 600;
		cursor: pointer;
	}
	textarea {
		display: block;
		width: 100%;
		margin-block-end: 0.75rem;
		font-family: ui-monospace, monospace;
		overflow-wrap: anywhere;
	}
	details p {
		margin-block-start: 1rem;
	}
	.scroll {
		max-height: 26rem;
		overflow: auto;
	}
	table {
		width: 100%;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}
	th,
	td {
		padding: 0.4rem 0.6rem;
		border-block-end: 1px solid var(--border);
		text-align: end;
	}
	th:first-child {
		padding-inline-start: 0;
		text-align: start;
	}
	thead th {
		position: sticky;
		inset-block-start: 0;
		background: var(--bg);
	}
	@media (min-width: 900px) {
		.two {
			grid-template-columns: 20rem minmax(0, 1fr);
		}
		.two > section {
			order: 0;
		}
	}
</style>

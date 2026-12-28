<script lang="ts">
	import { page } from '$app/state';
	import CopyButton from '#lib/CopyButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { embedCode, embedHeight } from '#lib/embeds.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const country = $derived(
		data.countries.find((c) => c.slug === page.url.searchParams.get('country')) ?? data.countries[0]
	);
	const charts = $derived([
		...data.sets.map(({ key, title, year }) => ({
			key,
			text: `${title}, ${year}`,
			title: `${title}, ${year}`,
			path: `/embed/people/${key}`
		})),
		{ key: 'regions', text: m.charts_regions(), title: m.charts_regions(), path: '/embed/regions' },
		{
			key: 'country',
			text: m.charts_country(),
			title: country.name,
			path: `/embed/country/${country.slug}`
		}
	]);
	const chart = $derived(
		charts.find((c) => c.key === page.url.searchParams.get('chart')) ?? charts[0]
	);
	const code = $derived(embedCode(chart.key, chart.path, chart.title));
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.charts_title()} description={m.charts_intro()} listed={false} />
<div class="section col">
	<h1>{m.charts_title()}</h1>
	<p class="muted intro">{m.charts_intro()}</p>
	<Pills
		label={m.charts_choose()}
		items={charts.map(({ key, text }) => ({
			key,
			text,
			href: `?chart=${key}`,
			on: key === chart.key
		}))}
	/>
	{#if chart.key === 'country'}
		<form>
			<input type="hidden" name="chart" value="country" />
			<div>
				<label for="country">{m.charts_country_choose()}</label>
				<select id="country" name="country" value={country.slug}>
					{#each data.countries as { slug, name } (slug)}<option value={slug}>{name}</option>{/each}
				</select>
			</div>
			<button class="btn">{m.charts_show()}</button>
		</form>
	{/if}
	<div class="two">
		<section>
			<h2>{m.charts_code()}</h2>
			<label>
				<span class="unseen">{m.charts_code()}</span>
				<textarea class="small" readonly rows="6" value={code}></textarea>
			</label>
			<CopyButton text={code} label={m.charts_copy()} />
			<p class="small muted">{m.charts_terms()}</p>
		</section>
		<section>
			<h2>{m.charts_preview()}</h2>
			{#key chart.path}
				<iframe
					class="card"
					src={localizeHref(chart.path)}
					title={chart.title}
					height={embedHeight(chart.key)}
				></iframe>
			{/key}
		</section>
	</div>
</div>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	form {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		align-items: end;
		margin-block-start: 1.5rem;
	}
	form label {
		font-size: var(--fs-small);
		font-weight: 600;
	}
	select {
		display: block;
		min-height: 44px;
		padding: 0.4rem 0.75rem;
	}
	select,
	textarea {
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font-family: inherit;
		font-size: var(--fs-body);
	}
	textarea {
		display: block;
		width: 100%;
		margin-block-end: 0.75rem;
		padding: 0.75rem;
		font-family: ui-monospace, monospace;
		font-size: var(--fs-small);
		overflow-wrap: anywhere;
	}
	.two {
		display: grid;
		gap: 2.5rem 3rem;
		margin-block-start: 2.5rem;
	}
	h2 {
		margin-block-end: 0.75rem;
	}
	section p {
		margin-block-start: 1rem;
	}
	iframe {
		display: block;
		width: 100%;
		max-width: 40rem;
	}
	@media (min-width: 900px) {
		.two {
			grid-template-columns: 2fr 3fr;
		}
	}
</style>

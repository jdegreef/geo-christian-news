<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { GOVERNMENT, SOCIETY } from '#lib/freedom.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const country = $derived(data.country);
	const name = $derived(country.name);
	const year = $derived(String(country.year));
	const plain = $derived(new Intl.NumberFormat(getLocale()));
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead
	title={m.freedom_country_title({ name })}
	description={m.freedom_country_intro({ name, year })}
	listed={false}
/>
<div class="section col">
	<h1>{m.freedom_country_title({ name })}</h1>
	<p class="muted intro">{m.freedom_country_intro({ name, year })}</p>
	{#if country.government === null || country.society === null}
		<p class="unscored">{m.freedom_unscored_note({ name })}</p>
	{/if}
	<dl class="levels">
		{#if country.government !== null && country.society !== null}
			<div class="card">
				<dt>{m.freedom_government()}</dt>
				<dd>{GOVERNMENT[country.government]()}</dd>
			</div>
			<div class="card">
				<dt>{m.freedom_society()}</dt>
				<dd>{SOCIETY[country.society]()}</dd>
			</div>
		{/if}
		{#if country.pressure}
			<div class="card">
				<dt>{m.freedom_pressure()}</dt>
				<dd>{m.freedom_pressure_value({ n: plain.format(country.pressure.value) })}</dd>
				<dd class="small muted">
					{m.freedom_pressure_note({ year: String(country.pressure.year) })}
				</dd>
			</div>
		{/if}
	</dl>
	{#if country.answers.length}
		<h2>{m.freedom_answers()}</h2>
		<p class="muted">{m.freedom_answers_note({ year })}</p>
		<dl class="answers">
			{#each country.answers as { key, ask, answer } (key)}
				<div>
					<dt>{ask}</dt>
					<dd>{answer}</dd>
				</div>
			{/each}
		</dl>
	{/if}
	<SourceLine
		sources={[
			...(country.answers.length ? [country.source] : []),
			country.levels_source,
			...(country.pressure ? [country.pressure.source] : [])
		]}
	/>
	<p class="small muted">{m.sources_note()}</p>
	<p class="links">
		<a class="btn btn-primary" href={localizeHref(`/countries/${country.slug}`)}>
			{m.then_country_page({ name })}
		</a>
		<a class="btn" href={localizeHref(`/then-and-now/${country.slug}`)}>
			{m.then_country_title({ name })}
		</a>
		<a class="btn" href={localizeHref('/freedom')}>{m.freedom_all()}</a>
	</p>
</div>

<style>
	.intro {
		margin-block: 0.5rem 2rem;
	}
	.unscored {
		margin-block-end: 1.5rem;
	}
	h2 {
		margin-block-end: 0.6rem;
	}
	dl,
	dd {
		margin: 0;
	}
	.levels {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(16rem, 100%), 1fr));
		gap: 1rem;
		margin-block-end: 2.75rem;
	}
	.card {
		padding: 1.25rem;
	}
	.card dt {
		font-size: var(--fs-small);
		color: var(--muted);
	}
	.card dt + dd {
		font: 600 1.4rem / 1.35 var(--font-display);
	}
	.answers {
		margin-block: 1.25rem 1.5rem;
	}
	.answers div {
		display: grid;
		gap: 0.2rem 2.5rem;
		padding-block: 0.9rem;
		border-block-start: 1px solid var(--border);
	}
	.answers dt {
		font-weight: 600;
	}
	.links {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		max-width: none;
		margin-block-start: 2rem;
	}
	@media (min-width: 700px) {
		.answers div {
			grid-template-columns: minmax(0, 20rem) minmax(0, 1fr);
		}
	}
</style>

<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { shortDate } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { searchHref } from '#lib/search.ts';
	import type { Figure } from '#lib/types.ts';

	let { data } = $props();
	const found = $derived(data.found);
	const answered = $derived(found.answers.length + found.figures.length > 0);

	const compact = new Intl.NumberFormat(getLocale(), {
		notation: 'compact',
		maximumFractionDigits: 1
	});
	const labels: Record<string, (words: { year: string }) => string> = {
		christians: m.christians,
		christian_share: m.christian_share,
		population: m.population,
		pressure: m.pressure_score,
		literacy: m.literacy,
		life_expectancy: m.life_expectancy,
		internet_share: m.internet_share
	};
	const PERCENT = ['christian_share', 'literacy', 'internet_share'];
	const shown = (f: Figure) =>
		`${compact.format(f.value)}${PERCENT.includes(f.measure) ? '%' : ''}`;
	const href = (question: string) => `?${new URLSearchParams({ q: question })}`;
</script>

<PageHead title={m.ask_title()} description={m.ask_intro()} listed={false} />
<div class="section col page">
	<h1>{m.ask_title()}</h1>
	<p class="lead">{m.ask_intro()}</p>
	<!-- A plain form, so it works before scripts load and without them. -->
	<form action={localizeHref('/ask')}>
		{#key found.question}
			<input
				class="field"
				type="search"
				name="q"
				required
				minlength="2"
				maxlength="100"
				autocomplete="off"
				aria-label={m.ask_label()}
				placeholder={m.ask_label()}
				value={found.question}
			/>
		{/key}
		<button class="btn btn-solid">{m.ask_send()}</button>
	</form>

	<div role="status">
		{#if found.question}
			{#if found.corrected}
				<p class="muted">{m.ask_corrected({ question: found.corrected })}</p>
			{/if}
			{#if !answered}
				<p class="none">{m.ask_none()}</p>
				<p>{m.ask_none_help()}</p>
			{/if}
		{/if}
	</div>

	{#if answered}
		<section>
			<h2>{m.ask_found()}</h2>
			{#if found.figures.length}
				<ul class="figures">
					{#each found.figures as figure, i (i)}
						<li class="card">
							{figure.country}
							<b>{shown(figure)}</b>
							{labels[figure.measure]({ year: String(figure.year) })}
							<a class="source" href={figure.source.url}>{figure.source.publisher}</a>
						</li>
					{/each}
				</ul>
			{/if}
			<ol>
				{#each found.answers as answer (answer.path + answer.text)}
					<li class="card">
						{#if answer.date}<p class="eyebrow muted">{shortDate(answer.date)}</p>{/if}
						<blockquote>{answer.text}</blockquote>
						<p class="small">
							{#if answer.sources.length}
								{m.ask_sources()}
								{#each answer.sources as source, i (source.url)}{i ? ', ' : ' '}<a
										class="source"
										href={source.url}
									>
										{source.publisher}{source.title ? `, ${source.title}` : ''}
									</a>{/each}
							{:else}
								{m.ask_sources_page()}
							{/if}
						</p>
						<a class="go" href={localizeHref(answer.path)}>{m.ask_read({ title: answer.title })}</a>
					</li>
				{/each}
			</ol>
			<p class="muted">{m.ask_found_note()}</p>
		</section>
	{/if}

	{#if found.question}
		<p><a href={searchHref(found.question)}>{m.ask_search()}</a></p>
	{/if}
	{#if !answered}
		<section>
			<h2>{m.ask_try()}</h2>
			<ul class="examples">
				{#each m.ask_examples().split('|') as example (example)}
					<li><a href={href(example)}>{example}</a></li>
				{/each}
			</ul>
		</section>
	{/if}
</div>

<style>
	.page > * {
		max-width: 48rem;
	}
	.lead {
		margin-block: 0.75rem 1.5rem;
		font-size: 1.125rem;
	}
	form {
		display: flex;
		gap: 0.5rem;
		margin-block-end: 1.5rem;
	}
	.field {
		flex: 1;
	}
	.none {
		margin-block-start: 0.5rem;
		font: 600 var(--fs-h3) / 1.4 var(--font-display);
	}
	section {
		margin-block: 2rem 1.5rem;
	}
	h2 {
		margin-block-end: 1rem;
	}
	ol {
		display: grid;
		gap: 1rem;
		margin-block-end: 1.25rem;
	}
	ol .card {
		display: grid;
		gap: 0.6rem;
		padding: 1.25rem;
	}
	blockquote {
		margin: 0;
		font-size: 1.0625rem;
		line-height: 1.65;
	}
	li p {
		overflow-wrap: anywhere;
	}
	.go {
		padding-block: 0.4rem;
		font-weight: 600;
	}
	.figures {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(13rem, 100%), 1fr));
		gap: 1rem;
		margin-block-end: 1rem;
	}
	.figures li {
		display: grid;
		gap: 0.2rem;
		padding: 1.25rem;
	}
	.figures b {
		font: 600 2.25rem / 1.1 var(--font-display);
	}
	.examples li {
		border-block-start: 1px solid var(--border);
	}
	.examples a {
		display: block;
		padding-block: 0.7rem;
	}
</style>

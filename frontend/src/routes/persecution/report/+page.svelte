<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const title = $derived(m.persecution_report({ year: String(data.places.year) }));
	const sources = $derived([
		...new Map(
			[
				...data.minute.sources,
				...data.figures.map(({ source }) => source),
				data.places.source,
				...data.places.causes.flatMap((cause) => cause.sources)
			].map((source) => [source.key, source])
		).values()
	]);
</script>

<PageHead {title} description={m.persecution_report_intro()} listed={false} />
<Sheet back="/persecution" label={m.persecution_title()}>
	<h1>{title}</h1>
	<p class="lead">{data.minute.text}</p>

	<h2>{m.persecution_numbers()}</h2>
	<ul class="numbers">
		{#each data.figures as { n, text, source } (text)}
			<li><b>{n}</b> {text}. <span class="muted">{source.publisher}</span></li>
		{/each}
	</ul>
	<p class="muted">{m.persecution_numbers_note()}</p>

	<h2>{m.persecution_countries_title()}</h2>
	<ol class="countries">
		{#each data.places.countries as { slug, rank, name, score } (slug)}
			<li><span class="muted">{rank}</span> {name} <b>{score}</b></li>
		{/each}
	</ol>
	<p class="muted">{m.source()} {data.places.source.publisher}, {data.places.source.title}</p>

	<h2>{m.persecution_causes()}</h2>
	{#each data.places.causes as { title, text } (title)}
		<p><b>{title}.</b> {text}</p>
	{/each}

	<h2>{m.persecution_forms()}</h2>
	{#each data.forms as { title, summary } (title)}
		<p><b>{title}.</b> {summary}</p>
	{/each}

	<h2>{m.persecution_week()}</h2>
	{#each data.week as { title, text } (title)}
		<p><b>{title}.</b> {text}</p>
	{/each}

	<h2>{m.sources()}</h2>
	<ul class="sources">
		{#each sources as { key, publisher, title, url } (key)}
			<li>{publisher}, <a href={url}>{title}</a></li>
		{/each}
	</ul>
</Sheet>

<style>
	h2 {
		margin-block: 1.75rem 0.6rem;
		break-after: avoid;
		font-size: 1.3rem;
	}
	p {
		max-width: none;
		margin-block-start: 0.5rem;
	}
	.lead {
		margin-block-start: 1rem;
		font: 400 1.15rem / 1.5 var(--font-display);
	}
	.numbers {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(14rem, 100%), 1fr));
		gap: 0.9rem 1.5rem;
	}
	.numbers b {
		display: block;
		font: 600 1.5rem / 1.2 var(--font-display);
	}
	.countries {
		columns: 11rem;
		column-gap: 1.5rem;
	}
	.countries li {
		display: grid;
		grid-template-columns: 1.6rem 1fr auto;
		break-inside: avoid;
		border-block-end: 1px solid var(--border);
	}
	.sources {
		font-size: var(--fs-eyebrow);
		overflow-wrap: anywhere;
	}
</style>

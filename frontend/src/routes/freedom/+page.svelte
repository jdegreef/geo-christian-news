<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { GOVERNMENT } from '#lib/freedom.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const freedom = $derived(data.freedom);
	const year = $derived(String(freedom.year));
	const groups = $derived(
		[
			...GOVERNMENT.map((name, level) => ({ name, level })),
			{ name: m.freedom_unscored, level: null }
		]
			.map(({ name, level }) => ({
				name: name(),
				shade: level === null ? 0 : level + 1,
				countries: freedom.countries.filter((c) => c.government === level)
			}))
			.filter((group) => group.countries.length)
	);
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.freedom_title()} description={m.freedom_intro()} listed={false} />
<div class="section col">
	<h1>{m.freedom_title()}</h1>
	<p class="muted intro">{m.freedom_intro()}</p>
	<figure>
		<blockquote>{m.freedom_article()}</blockquote>
		<figcaption>
			<a class="source" href={freedom.article.url}>{m.freedom_article_name()}</a>
		</figcaption>
	</figure>

	<h2>{m.freedom_world({ year })}</h2>
	<p class="muted">{m.freedom_world_note()}</p>
	<ul class="world">
		{#each freedom.world as { n, text } (text)}
			<li><b>{n}</b> {text}</li>
		{/each}
	</ul>
	<SourceLine sources={[freedom.world[0].source]} />
</div>
<section class="section band">
	<div class="col">
		<h2>{m.freedom_levels()}</h2>
		<p class="muted">{m.freedom_levels_note({ year })}</p>
		{#each groups as group (group.name)}
			<h3><i data-chart data-shade={group.shade}></i>{group.name}</h3>
			<ul class="countries">
				{#each group.countries as country (country.slug)}
					<li><a href={localizeHref(`/freedom/${country.slug}`)}>{country.name}</a></li>
				{/each}
			</ul>
		{/each}
		<SourceLine sources={[freedom.source]} />
		<p class="small muted">{m.sources_note()}</p>
	</div>
</section>

<style>
	.intro {
		margin-block: 0.5rem 2rem;
	}
	blockquote {
		max-width: 44rem;
		margin: 0;
		padding-inline-start: 1.25rem;
		border-inline-start: 3px solid var(--gold);
		font: 400 1.25rem / 1.5 var(--font-display);
	}
	figcaption {
		margin-block: 0.6rem 3rem;
		padding-inline-start: 1.4rem;
	}
	.world {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(13rem, 100%), 1fr));
		gap: 1.5rem 2.5rem;
		margin-block: 1.25rem;
	}
	.world b {
		display: block;
		font: 600 2rem / 1.2 var(--font-display);
	}
	h2 {
		margin-block-end: 0.6rem;
	}
	h3 {
		margin-block: 2rem 0.6rem;
	}
	i {
		display: inline-block;
		width: 0.9rem;
		height: 0.9rem;
		margin-inline-end: 0.5rem;
		border-radius: 3px;
		background: color-mix(in srgb, var(--border-strong) 45%, var(--bg));
	}
	i[data-shade='1'] {
		background: var(--step-1);
	}
	i[data-shade='2'] {
		background: var(--step-2);
	}
	i[data-shade='3'] {
		background: var(--step-3);
	}
	i[data-shade='4'] {
		background: var(--step-4);
	}
	.countries {
		display: flex;
		flex-wrap: wrap;
		gap: 0 1.5rem;
		margin-block-end: 1rem;
	}
	.countries a {
		display: inline-block;
		padding-block: 0.4rem;
	}
</style>

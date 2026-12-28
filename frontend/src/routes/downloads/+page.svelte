<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const words: Record<string, { name: () => string; note: () => string }> = {
		'life-by-country': { name: m.downloads_life, note: m.downloads_life_note },
		'people-for-each-priest': { name: m.downloads_priests, note: m.downloads_priests_note },
		'country-timelines': { name: m.downloads_countries, note: m.downloads_countries_note },
		'world-timeline': { name: m.downloads_world, note: m.downloads_world_note },
		sources: { name: m.downloads_sources, note: m.downloads_sources_note }
	};
	const number = $derived(new Intl.NumberFormat(getLocale()));
	const elsewhere = [
		['Pew Research Center', 'https://www.pewresearch.org/tools-and-resources/'],
		['Open Doors', 'https://www.opendoors.org/en/persecution/countries/']
	];
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.downloads_title()} description={m.downloads_intro()} listed={false} />
<div class="section col">
	<h1>{m.downloads_title()}</h1>
	<p class="muted intro">{m.downloads_intro()}</p>
	<ul class="files">
		{#each data.files as { key, rows } (key)}
			{const name = $derived(words[key].name())}
			<li>
				<h2>{name}</h2>
				<p>{words[key].note()}</p>
				<a
					class="btn btn-primary"
					href={localizeHref(`/downloads/${key}.csv`)}
					data-sveltekit-reload
					download
				>
					{m.downloads_get({ name, n: number.format(rows) })}
				</a>
			</li>
		{/each}
	</ul>
	<h2>{m.downloads_missing()}</h2>
	<p>{m.downloads_missing_note()}</p>
	<ul>
		{#each elsewhere as [name, url] (url)}<li><a class="source" href={url}>{name}</a></li>{/each}
	</ul>
</div>

<style>
	.intro {
		margin-block: 0.5rem 2rem;
	}
	h2 {
		margin-block-end: 0.6rem;
	}
	.files {
		margin-block-end: 3rem;
	}
	.files li {
		padding-block: 1.5rem;
		border-block-start: 1px solid var(--border);
	}
	.files h2 {
		font-size: var(--fs-h3);
	}
	.files p {
		margin-block: 0.35rem 0.9rem;
	}
</style>

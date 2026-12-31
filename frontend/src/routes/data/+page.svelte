<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	const groups: { title: () => string; pages: [string, () => string, () => string][] }[] = [
		{
			title: m.data_see,
			pages: [
				['/hundred', m.hundred_title, m.data_hundred_line],
				['/then-and-now', m.then_title, m.data_then_line],
				['/bible-translation', m.bible_title, m.data_bible_line],
				['/freedom', m.freedom_title, m.data_freedom_line],
				['/missionaries', m.mission_title, m.data_missionaries_line]
			]
		},
		{
			title: m.data_use,
			pages: [
				['/chart-builder', m.builder_title, m.builder_note],
				['/facts/library', m.library_title, m.library_intro],
				['/charts', m.charts_title, m.data_charts_line],
				['/downloads', m.downloads_title, m.data_downloads_line]
			]
		},
		{
			title: m.data_more,
			pages: [
				['/rankings', m.rank_title, m.rank_intro],
				['/needs', m.needs_title, m.needs_intro],
				['/compare', m.compare, m.compare_intro],
				['/facts', m.facts_title, m.facts_page_intro]
			]
		}
	];
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.data_title()} description={m.data_intro()} listed={false} />
<div class="section col">
	<h1>{m.data_title()}</h1>
	<p class="muted">{m.data_intro()}</p>
	{#each groups as { title, pages } (title)}
		<h2>{title()}</h2>
		<ul>
			{#each pages as [path, name, line] (path)}
				<li class="card">
					<h3><a href={localizeHref(path)}>{name()}</a></h3>
					<p class="muted">{line()}</p>
				</li>
			{/each}
		</ul>
	{/each}
</div>

<style>
	h2 {
		margin-block: 3rem 1rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1.25rem;
	}
	li {
		position: relative;
		padding: 1.5rem;
	}
	li:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
	}
	h3 a {
		color: var(--text);
	}
	/* The whole card is the link. */
	h3 a::after {
		content: '';
		position: absolute;
		inset: 0;
	}
	p {
		margin-block-start: 0.4rem;
	}
</style>

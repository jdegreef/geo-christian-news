<script lang="ts">
	import CopyButton from '#lib/CopyButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { Run } from '#lib/search.ts';
	import type { FactKind, Library } from '#lib/types.ts';

	let { data } = $props();
	const { library, asked } = $derived(data);

	const KINDS: Record<FactKind, () => string> = {
		fact: m.library_fact,
		number: m.library_number,
		history: m.library_history,
		moment: m.library_moment,
		article: m.library_article
	};
	const all = $derived(Object.values(library.counts).reduce((a, b) => a + b, 0));

	/** The same search with something changed, from its first page. */
	function href(change: Partial<typeof asked>) {
		const params = new URLSearchParams();
		for (const [key, value] of Object.entries({ ...asked, page: '', ...change }))
			if (value) params.set(key, value);
		return `${localizeHref('/facts/library')}${params.size ? `?${params}` : ''}`;
	}
	const kinds = $derived([
		{ key: 'all', text: `${m.search_all()} (${all})`, href: href({ kind: '' }), on: !asked.kind },
		...Object.entries(KINDS)
			.map(([key, name]) => ({ key: key as FactKind, name }))
			.filter(({ key }) => library.counts[key] || key === asked.kind)
			.map(({ key, name }) => ({
				key,
				text: `${name()} (${library.counts[key]})`,
				href: href({ kind: key }),
				on: key === asked.kind
			}))
	]);

	const plain = (runs: Run[]) => runs.map((run) => run.text).join('');
	const quote = ({ title, text, sources }: Library['facts'][number]) =>
		`${plain(title)}: ${plain(text)}\n${sources
			.map((s) => `${s.publisher}, ${s.title}, ${s.url}`)
			.join('\n')}`;
</script>

{#snippet marked(runs: Run[])}
	{#each runs as run, i (i)}{#if run.mark}<mark>{run.text}</mark>{:else}{run.text}{/if}{/each}
{/snippet}

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.library_title()} description={m.library_intro()} listed={false} />
<div class="section col">
	<h1>{m.library_title()}</h1>
	<p class="muted intro">{m.library_intro()}</p>

	<form action={localizeHref('/facts/library')} role="search">
		<div class="words">
			<label for="q">{m.library_words()}</label>
			<input id="q" class="field" type="search" name="q" maxlength="100" value={asked.q} />
		</div>
		<div>
			<label for="country">{m.charts_country_choose()}</label>
			<select id="country" class="field" name="country" value={asked.country}>
				<option value="">{m.library_every_country()}</option>
				{#each library.countries as { slug, name } (slug)}
					<option value={slug}>{name}</option>
				{/each}
			</select>
		</div>
		<div>
			<label for="topic">{m.library_topic()}</label>
			<select id="topic" class="field" name="topic" value={asked.topic}>
				<option value="">{m.library_every_topic()}</option>
				{#each library.topics as { slug, name } (slug)}
					<option value={slug}>{name}</option>
				{/each}
			</select>
		</div>
		{#if asked.kind}<input type="hidden" name="kind" value={asked.kind} />{/if}
		<button class="btn btn-solid">{m.library_find()}</button>
	</form>

	<Pills label={m.search_filter()} items={kinds} />

	<p class="count muted" role="status">
		{#if library.corrected}{m.search_corrected({ query: library.corrected })}{/if}
		{#if library.partial}{m.search_partial()}{/if}
		{library.found ? m.library_count({ n: library.found }) : m.library_none()}
		{#if asked.q || asked.country || asked.topic || asked.kind}
			<a href={localizeHref('/facts/library')}>{m.library_clear()}</a>
		{/if}
	</p>

	<ul class="facts">
		{#each library.facts as fact (fact.path + plain(fact.text))}
			<li class="card">
				<p class="small muted">{KINDS[fact.kind]()}</p>
				<h2><a href={localizeHref(fact.path)}>{@render marked(fact.title)}</a></h2>
				<p>{@render marked(fact.text)}</p>
				<SourceLine sources={fact.sources} />
				<CopyButton text={quote(fact)} label={m.copy()} />
			</li>
		{/each}
	</ul>

	{#if library.pages > 1}
		<nav aria-label={m.library_pages()}>
			{#if library.page > 1}
				<a class="btn" rel="prev" href={href({ page: String(library.page - 1) })}>
					{m.library_previous()}
				</a>
			{/if}
			<span>{m.library_page({ page: library.page, pages: library.pages })}</span>
			{#if library.page < library.pages}
				<a class="btn" rel="next" href={href({ page: String(library.page + 1) })}>
					{m.library_next()}
				</a>
			{/if}
		</nav>
	{/if}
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
		margin-block-end: 1.5rem;
	}
	form > div {
		flex: 1 1 11rem;
	}
	form > .words {
		flex: 3 1 18rem;
	}
	label {
		font-size: var(--fs-small);
		font-weight: 600;
	}
	form .field {
		display: block;
		width: 100%;
		margin-block-start: 0.3rem;
	}
	.count {
		margin-block: 1.25rem;
	}
	.facts {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(21rem, 100%), 1fr));
		gap: 1.25rem;
	}
	li {
		display: flex;
		flex-direction: column;
		gap: 0.6rem;
		min-width: 0;
		padding: 1.25rem;
	}
	h2 {
		font-size: var(--fs-h3);
	}
	h2 a {
		color: inherit;
	}
	/* The button at the foot of every card, however long its words. */
	li :global(.btn) {
		align-self: start;
		margin-block-start: auto;
	}
	mark {
		border-radius: 3px;
		background: color-mix(in srgb, var(--gold) 30%, transparent);
		color: inherit;
	}
	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 1rem;
		align-items: center;
		justify-content: center;
		margin-block-start: 2.5rem;
	}
</style>

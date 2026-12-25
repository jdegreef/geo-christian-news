<script lang="ts">
	import { onMount } from 'svelte';
	import { afterNavigate, beforeNavigate, goto } from '$app/navigation';
	import { navigating } from '$app/state';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import SearchHit from '#lib/SearchHit.svelte';
	import {
		countryHref,
		forgetSearches,
		keyFigures,
		kinds,
		recentSearches,
		rememberSearch,
		searchHref,
		total
	} from '#lib/search.ts';

	let { data } = $props();
	const found = $derived(data.found);
	const count = $derived(total(found));
	const groups = $derived(
		kinds
			.map((k) => ({ ...k, count: found.counts[k.type] }))
			.filter((k) => k.count > 0)
			.map((k) => ({ ...k, hits: found.hits.filter((h) => h.type === k.type) }))
	);
	const shown = $derived(data.type ? groups.filter((g) => g.type === data.type) : groups);
	const searched = $derived(found.query.length > 1);

	// svelte-ignore state_referenced_locally
	let q = $state(data.found.query);
	let input = $state<HTMLInputElement>();
	let recent = $state<string[]>([]);
	let timer: ReturnType<typeof setTimeout> | undefined;
	/** The navigation under way came from typing here, so the box is already right. */
	let typing = false;

	onMount(() => {
		recent = recentSearches();
		// Not on a phone, where the keyboard would cover the results.
		if (!q && matchMedia('(pointer: fine)').matches) input?.focus();
	});
	beforeNavigate(() => clearTimeout(timer));
	afterNavigate(() => {
		if (!typing) q = data.found.query;
		typing = false;
	});

	function oninput() {
		clearTimeout(timer);
		timer = setTimeout(() => {
			typing = true;
			const term = q.trim();
			goto(term ? searchHref(term) : localizeHref('/search'), {
				replace: true,
				reset: false
			});
		}, 200);
	}

	function forget() {
		forgetSearches();
		recent = [];
	}
	const remember = () => rememberSearch(found.query);
</script>

<svelte:head>
	<title>{m.search()} | {m.site_name()}</title>
	<meta name="robots" content="noindex, follow" />
</svelte:head>

<div class="page">
	<h1>{m.search_title()}</h1>
	<!-- A plain form, so search works before scripts load and without them. -->
	<form role="search" action={localizeHref('/search')}>
		<input
			bind:this={input}
			bind:value={q}
			{oninput}
			type="search"
			name="q"
			maxlength="100"
			autocomplete="off"
			aria-label={m.search_placeholder()}
			placeholder={m.search_placeholder()}
		/>
		<button>{m.search()}</button>
	</form>

	<div class={{ stale: navigating.to?.route.id === '/search' }}>
		{#if !searched}
			{#if recent.length}
				<section>
					<h2>{m.search_recent()}</h2>
					<div class="chips">
						{#each recent as term (term)}<a href={searchHref(term)}>{term}</a>{/each}
						<button onclick={forget}>{m.search_clear()}</button>
					</div>
				</section>
			{/if}
			{@render waysIn()}
		{:else}
			<p class="note" role="status">
				{#if !count}{m.search_none({ query: found.query })}
				{:else}
					{#if found.corrected}{m.search_corrected({ query: found.corrected })}{/if}
					{#if found.partial}{m.search_partial()}{/if}
					{m.search_count({ n: count })}
				{/if}
			</p>
			{#if !count}
				<p>{m.search_none_help()}</p>
				{@render waysIn()}
			{/if}

			{#if groups.length > 1 || data.type}
				<nav aria-label={m.search_filter()}>
					<a href={searchHref(found.query)} aria-current={data.type ? undefined : 'page'}>
						{m.search_all()}
					</a>
					{#each groups as group (group.type)}
						<a
							href={searchHref(found.query, group.type)}
							aria-current={data.type === group.type ? 'page' : undefined}
						>
							{group.label()} <span>{group.count}</span>
						</a>
					{/each}
				</nav>
			{/if}

			{#if !data.type}
				{#each found.named as country (country.slug)}
					<article>
						<h2>
							<a href={countryHref(country.slug)} onclick={remember}>{country.name}</a>
						</h2>
						{#if country.headline}<p>{country.headline}</p>{/if}
						<ul class="figures">
							{#each keyFigures(country.figures) as figure (figure.label)}
								<li>
									<b>{figure.value}</b>
									{figure.label}
									<a href={figure.source.url}>{figure.source.publisher}</a>
								</li>
							{/each}
						</ul>
						<a class="go" href={countryHref(country.slug)} onclick={remember}>
							{m.search_open_country({ name: country.name })}
						</a>
					</article>
				{/each}
			{/if}

			{#each shown as group (group.type)}
				<section>
					<h2>{group.label()}</h2>
					<ul class="hits">
						{#each group.hits as hit (`${hit.country.slug}#${hit.anchor}`)}
							<li>
								<a href={countryHref(hit.country.slug, hit.anchor)} onclick={remember}>
									<SearchHit {hit} />
								</a>
							</li>
						{/each}
					</ul>
					{#if group.count > group.hits.length}
						{#if data.type}
							<a
								class="go"
								href={searchHref(found.query, group.type, data.limit + 20)}
								data-sveltekit-reset={false}
							>
								{m.search_more()}
							</a>
						{:else}
							<a class="go" href={searchHref(found.query, group.type)}>
								{m.search_show_all({ n: group.count })}
							</a>
						{/if}
					{/if}
				</section>
			{/each}
		{/if}
	</div>
</div>

{#snippet waysIn()}
	<section>
		<h2>{m.search_try()}</h2>
		<div class="chips">
			{#each m.search_examples().split('|') as term (term)}
				<a href={searchHref(term)}>{term}</a>
			{/each}
		</div>
	</section>
	<section>
		<h2>{m.search_browse()}</h2>
		<div class="chips">
			{#each data.countries as country (country.slug)}
				<a href={countryHref(country.slug)}>{country.name}</a>
			{/each}
		</div>
	</section>
{/snippet}

<style>
	.page {
		max-width: 48rem;
		margin-inline: auto;
		padding: 2rem 1.25rem 4rem;
	}
	h1 {
		font-size: var(--fs-h2);
	}
	h2 {
		font-size: var(--fs-h3);
		margin-block: 0 0.5rem;
	}
	form {
		display: flex;
		gap: 0.5rem;
		margin-block: 1rem;
	}
	input {
		flex: 1;
		min-width: 0;
		padding: 0.7rem 1rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-card);
		background: var(--surface);
		color: inherit;
		font: inherit;
	}
	.stale {
		opacity: 0.6;
	}
	.note {
		color: var(--muted);
	}
	section {
		margin-block-start: 2rem;
	}
	nav {
		display: flex;
		gap: 1.25rem;
		overflow-x: auto;
		margin-block-start: 1rem;
		border-block-end: 1px solid var(--border);
	}
	nav a {
		flex: none;
		padding-block: 0.7rem;
		border-block-end: 3px solid transparent;
		color: var(--muted);
		text-decoration: none;
	}
	nav a[aria-current] {
		border-color: var(--accent);
		color: var(--text);
	}
	article {
		margin-block-start: 1.5rem;
		padding: 1.25rem;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	article h2 a {
		color: inherit;
		text-decoration: none;
	}
	.figures {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr));
		gap: 1rem;
		margin-block: 1rem;
		padding: 0;
		list-style: none;
		font-size: var(--fs-small);
	}
	.figures b {
		display: block;
		font-family: var(--font-display);
		font-size: var(--fs-h2);
		line-height: 1.1;
	}
	.figures a {
		display: block;
		color: var(--muted);
	}
	.go {
		display: inline-block;
		padding-block: 0.6rem;
		color: var(--accent);
		font-weight: 600;
	}
	.hits {
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.hits li {
		border-block-start: 1px solid var(--border);
	}
	.hits a {
		display: block;
		padding-block: 0.8rem;
		color: inherit;
		text-decoration: none;
	}
	.hits a:hover {
		background: var(--surface-2);
	}
	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	.chips a {
		display: inline-flex;
		align-items: center;
		min-height: 44px;
		padding: 0.3rem 1rem;
		border: 1px solid var(--border-strong);
		border-radius: 999px;
		color: inherit;
		text-decoration: none;
	}
	.chips a:hover {
		border-color: var(--accent);
		color: var(--accent);
	}
</style>

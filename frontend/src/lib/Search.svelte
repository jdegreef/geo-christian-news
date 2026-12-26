<script lang="ts">
	/**
	 * The search button in the menu bar, and the search it opens over any page.
	 * Without scripts, and on a phone, the button is a plain link to /search.
	 */
	import { goto, beforeNavigate } from '$app/navigation';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import Icon from '#lib/Icon.svelte';
	import SearchHit from '#lib/SearchHit.svelte';
	import {
		countryHref,
		hitHref,
		keyFigures,
		recentSearches,
		rememberSearch,
		searchHref,
		total,
		type Found
	} from '#lib/search.ts';

	let dialog = $state<HTMLDialogElement>();
	let q = $state('');
	let found = $state<Found>();
	let failed = $state(false);
	let recent = $state<string[]>([]);
	let active = $state(-1);
	let shortcut = $state('⌘K');
	let timer: ReturnType<typeof setTimeout> | undefined;
	/** Only the newest request may write the results. */
	let turn = 0;

	const typed = $derived(q.trim().length > 1);
	const links = $derived(
		found
			? [...found.named.map((c) => countryHref(c.slug)), ...found.hits.map((h) => hitHref(h))]
			: []
	);

	$effect(() => {
		if (!/Mac|iPhone|iPad/.test(navigator.platform)) shortcut = 'Ctrl K';
	});
	$effect(() => {
		if (active >= 0)
			document.getElementById(`find-${active}`)?.scrollIntoView({ block: 'nearest' });
	});

	function open() {
		reset();
		q = '';
		recent = recentSearches();
		dialog?.showModal();
	}

	function reset() {
		clearTimeout(timer);
		turn++;
		found = undefined;
		failed = false;
		active = -1;
	}

	function search() {
		clearTimeout(timer);
		active = -1;
		if (!typed) return reset();
		timer = setTimeout(async () => {
			const mine = ++turn;
			try {
				const response = await fetch(
					`${localizeHref('/search/data')}?${new URLSearchParams({ q })}`
				);
				if (!response.ok) throw new Error(String(response.status));
				const result: Found = await response.json();
				if (mine !== turn) return;
				found = result;
				failed = false;
			} catch {
				if (mine !== turn) return;
				found = undefined;
				failed = true;
			}
		}, 150);
	}

	function use(term: string) {
		q = term;
		search();
	}

	function onkeydown(event: KeyboardEvent) {
		if (event.isComposing) return;
		const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
		if (step && links.length) {
			event.preventDefault();
			// -1 is the search box itself, so ↑ from the first result returns to it.
			active = ((active + 1 + step + links.length + 1) % (links.length + 1)) - 1;
		}
	}

	function onsubmit(event: SubmitEvent) {
		event.preventDefault();
		if (!typed) return;
		rememberSearch(q);
		goto(links[active] ?? searchHref(q.trim()));
		dialog?.close();
	}

	function onshortcut(event: KeyboardEvent) {
		if (event.key.toLowerCase() !== 'k' || !(event.metaKey || event.ctrlKey)) return;
		event.preventDefault();
		if (dialog?.open) dialog.close();
		else open();
	}

	function onbutton(event: MouseEvent) {
		const elsewhere = event.metaKey || event.ctrlKey || event.shiftKey;
		if (elsewhere || matchMedia('(max-width: 639.98px)').matches) return;
		event.preventDefault();
		open();
	}

	beforeNavigate(() => dialog?.close());
</script>

<svelte:window onkeydown={onshortcut} />

<a
	class="open"
	href={localizeHref('/search')}
	onclick={onbutton}
	aria-label={m.search()}
	aria-keyshortcuts="Meta+K Control+K"
>
	<Icon name="search" />
	<span aria-hidden="true">{m.search()}</span>
	<kbd data-keys={shortcut}></kbd>
</a>

<!-- Clicking outside the panel lands on the dialog itself. Esc closes it natively. -->
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
<dialog
	bind:this={dialog}
	aria-label={m.search_title()}
	onclick={(event) => event.target === dialog && dialog?.close()}
	onclose={reset}
>
	<div class="panel">
		<form role="search" {onsubmit}>
			<!-- svelte-ignore a11y_autofocus -->
			<input
				bind:value={q}
				oninput={search}
				{onkeydown}
				type="text"
				role="combobox"
				aria-expanded={links.length > 0}
				aria-controls="find-list"
				aria-autocomplete="list"
				aria-activedescendant={active >= 0 ? `find-${active}` : undefined}
				aria-label={m.search_placeholder()}
				placeholder={m.search_placeholder()}
				maxlength="100"
				autocomplete="off"
				spellcheck="false"
				enterkeyhint="search"
				autofocus
			/>
			<button type="button" class="close" onclick={() => dialog?.close()}>
				{m.search_close()}
			</button>
		</form>

		<div class="body">
			<p class="note" role="status">
				{#if failed}{m.unavailable()}
				{:else if found && !total(found)}{m.search_none({ query: found.query })}
				{:else if found?.corrected}{m.search_corrected({ query: found.corrected })}
				{:else if found?.partial}{m.search_partial()}{/if}
			</p>
			<p class="unseen" role="status">
				{found && total(found) ? m.search_count({ n: total(found) }) : ''}
			</p>
			<div id="find-list" role="listbox" aria-label={m.search_title()} hidden={!links.length}>
				{#each found?.named ?? [] as country, i (country.slug)}
					<a
						id="find-{i}"
						role="option"
						aria-selected={active === i}
						tabindex="-1"
						href={links[i]}
						onclick={() => rememberSearch(q)}
					>
						<b>{country.name}</b>
						{#each keyFigures(country.figures).slice(0, 2) as figure (figure.source.key + figure.label)}
							<small>{figure.value} {figure.label}</small>
						{/each}
					</a>
				{/each}
				{#each found?.hits ?? [] as hit, n (`${hit.country.slug}#${hit.anchor}`)}
					{const i = $derived(n + (found?.named.length ?? 0))}
					<a
						id="find-{i}"
						role="option"
						aria-selected={active === i}
						tabindex="-1"
						href={links[i]}
						onclick={() => rememberSearch(q)}
					>
						<SearchHit {hit} />
					</a>
				{/each}
			</div>
			{#if !typed}
				{#each [{ label: m.search_recent(), terms: recent }, { label: m.search_try(), terms: m
							.search_examples()
							.split('|') }] as group (group.label)}
					{#if group.terms.length}
						<p class="label">{group.label}</p>
						<div class="chips">
							{#each group.terms as term (term)}
								<button type="button" onclick={() => use(term)}>{term}</button>
							{/each}
						</div>
					{/if}
				{/each}
			{:else if found && total(found) > links.length}
				<a class="all" href={searchHref(q.trim())} onclick={() => rememberSearch(q)}>
					{m.search_see_all({ n: total(found) })}
				</a>
			{/if}
		</div>
		<p class="keys">{m.search_keys()}</p>
	</div>
</dialog>

<style>
	.open {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: 0.4rem;
		min-width: 44px;
		min-height: 44px;
		padding: 0.3rem 0.8rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--muted);
		font-size: var(--fs-small);
		text-decoration: none;
	}
	.open:hover {
		color: var(--text);
		border-color: var(--accent);
	}
	.open span,
	kbd {
		display: none;
	}
	kbd {
		min-width: 2.6em;
		text-align: center;
		font: inherit;
		font-size: 0.85em;
	}
	/* Drawn, not written, so it is not read out as part of the button's name. */
	kbd::before {
		content: attr(data-keys) / '';
	}
	dialog {
		width: min(100% - 2rem, 38rem);
		max-width: none;
		margin: 12dvh auto auto;
		padding: 0;
		border: 1px solid var(--border);
		border-radius: var(--radius-card);
		background: var(--surface);
		color: var(--text);
		box-shadow: var(--shadow-popover);
		overflow: hidden;
	}
	dialog::backdrop {
		background: rgb(0 0 0 / 0.4);
	}
	form {
		display: flex;
		border-block-end: 1px solid var(--border);
	}
	input {
		flex: 1;
		min-width: 0;
		padding: 1rem;
		border: 0;
		background: none;
		color: inherit;
		font: inherit;
	}
	input:focus-visible {
		outline-offset: -3px;
	}
	.close {
		border: 0;
		background: none;
		color: var(--muted);
		font: inherit;
		font-size: var(--fs-small);
		padding-inline: 1rem;
		cursor: pointer;
	}
	.body {
		max-height: 56dvh;
		overflow-y: auto;
		padding-block: 0.5rem;
	}
	.note:not(:empty),
	.label {
		margin: 0;
		padding: 0.5rem 1rem;
		font-size: var(--fs-small);
		color: var(--muted);
	}
	.body a {
		display: block;
		padding: 0.6rem 1rem;
		color: inherit;
		text-decoration: none;
	}
	.body a:hover,
	.body a[aria-selected='true'] {
		background: var(--surface-2);
	}
	.body small {
		display: block;
		font-size: var(--fs-small);
		color: var(--muted);
	}
	.body .all {
		color: var(--accent);
		font-weight: 600;
	}
	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		padding: 0 1rem 0.75rem;
	}
	.chips button {
		min-height: 36px;
		padding: 0.3rem 0.9rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-pill);
		background: none;
		color: inherit;
		font: inherit;
		font-size: var(--fs-small);
		cursor: pointer;
	}
	.chips button:hover {
		border-color: var(--accent);
		color: var(--accent);
	}
	.keys {
		max-width: none;
		margin: 0;
		padding: 0.5rem 1rem;
		border-block-start: 1px solid var(--border);
		font-size: var(--fs-small);
		color: var(--muted);
	}
	@media (hover: none) {
		.keys {
			display: none;
		}
	}
	@media (min-width: 1024px) {
		.open span {
			display: inline;
		}
	}
	@media (min-width: 1280px) and (hover: hover) {
		kbd {
			display: inline;
		}
	}
</style>

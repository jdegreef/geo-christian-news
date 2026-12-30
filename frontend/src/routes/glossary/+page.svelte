<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { WORD_GROUPS, type GlossaryWord } from '#lib/types.ts';

	let { data } = $props();
	const GROUPS = {
		belief: m.glossary_belief,
		worship: m.glossary_worship,
		people: m.glossary_people,
		churches: m.glossary_churches,
		history: m.glossary_history,
		bible: m.glossary_bible,
		mission: m.glossary_mission
	};

	let find = $state('');
	let group = $state<GlossaryWord['group']>();
	/** Letters alone, so that a search needs no accents or capitals. */
	const bare = (text: string) =>
		text.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase(getLocale());
	const wanted = $derived(bare(find.trim()));
	const shown = $derived(
		data.words
			.filter(
				(w) => (!group || w.group === group) && bare(`${w.word} ${w.meaning}`).includes(wanted)
			)
			// A word that begins with the letters comes before one whose meaning mentions them.
			.toSorted((a, b) => Number(starts(b)) - Number(starts(a)))
	);
	const starts = (w: GlossaryWord) => wanted !== '' && bare(w.word).startsWith(wanted);

	/** The words under each first letter. */
	const letters = $derived(
		Object.entries(
			Object.groupBy(shown, (w) => bare(w.word)[0].toLocaleUpperCase(getLocale()))
		).map(([letter, words]) => ({ letter, words: words ?? [] }))
	);
</script>

<PageHead title={m.glossary_title()} description={m.glossary_intro()} listed={false} />

<section class="section band">
	<div class="col">
		<h1>{m.glossary_title()}</h1>
		<p class="intro">{m.glossary_intro()}</p>
		<label>
			<span>{m.glossary_find()}</span>
			<input type="search" bind:value={find} autocomplete="off" />
		</label>
		<div class="groups" role="group" aria-label={m.glossary_title()}>
			<button aria-pressed={!group} onclick={() => (group = undefined)}>{m.glossary_all()}</button>
			{#each WORD_GROUPS as key (key)}
				<button aria-pressed={group === key} onclick={() => (group = key)}>{GROUPS[key]()}</button>
			{/each}
		</div>
		<p class="small muted" role="status">
			{shown.length ? m.glossary_shown({ n: String(shown.length) }) : m.glossary_none()}
		</p>
	</div>
</section>

<div class="section col">
	{#each letters as { letter, words } (letter)}
		<section class="letter">
			<h2>{letter}</h2>
			<dl>
				{#each words as { key, word, group: of, meaning, more, page, sources } (key)}
					<div id={key}>
						<dt>{word}</dt>
						<dd>
							<p>{meaning}</p>
							{#if more}<p>{more}</p>{/if}
							<p class="small muted">
								{GROUPS[of]()}.
								{#each sources as source, i (source.key)}{i ? '; ' : ''}<a
										class="source"
										href={source.url}
									>
										{source.publisher}, {source.title}
									</a>{/each}
							</p>
							{#if page}
								<p class="small">
									<a href={localizeHref(`/${page}`)}>{m.glossary_more({ word })}</a>
								</p>
							{/if}
						</dd>
					</div>
				{/each}
			</dl>
		</section>
	{/each}
</div>

<style>
	.intro {
		margin-block: 0.75rem 1.5rem;
		font-size: 1.125rem;
	}
	label span {
		display: block;
		margin-block-end: 0.35rem;
		font-weight: 600;
	}
	input {
		width: min(100%, 26rem);
		min-height: 48px;
		padding: 0.6rem 1rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font: inherit;
	}
	.groups {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin-block: 1rem;
	}
	.groups button {
		min-height: 44px;
		padding: 0.4rem 1rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--text);
		font: 600 var(--fs-small) / 1.4 var(--font-sans);
		cursor: pointer;
	}
	.groups button:hover {
		border-color: var(--accent);
	}
	.groups button[aria-pressed='true'] {
		border-color: var(--bar-strong);
		background: var(--accent-soft);
		color: var(--accent);
	}
	.letter {
		display: grid;
		gap: 0.5rem 2rem;
	}
	.letter + .letter {
		margin-block-start: 1.5rem;
		padding-block-start: 1.5rem;
		border-block-start: 1px solid var(--border);
	}
	h2 {
		padding-block-start: 0.6rem;
		color: var(--hue-ochre);
	}
	dl > div {
		padding-block: 0.75rem;
		/* Clear of the menu bar when a link leads here. */
		scroll-margin-block-start: 5.5rem;
	}
	dl > div:target {
		margin-inline: -1rem;
		padding-inline: 1rem;
		border-radius: var(--radius-sm);
		background: var(--accent-soft);
	}
	dt {
		font: 600 var(--fs-h3) / 1.4 var(--font-display);
	}
	dd {
		display: grid;
		gap: 0.35rem;
		margin: 0;
	}
	@media (min-width: 720px) {
		.letter {
			grid-template-columns: 4rem minmax(0, 1fr);
		}
		dl > div {
			display: grid;
			grid-template-columns: 13rem minmax(0, 1fr);
			gap: 1.5rem;
		}
	}
</style>

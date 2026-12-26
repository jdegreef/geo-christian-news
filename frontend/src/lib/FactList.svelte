<script lang="ts" module>
	import { m } from '#lib/paraglide/messages.js';
	import type { Line } from '#lib/types.ts';

	export const withSource = ({ text, source, country }: Line) =>
		`${country ? `${country.name}: ` : ''}${text}\n${m.source()}: ${source.publisher}, ${source.title}, ${source.url}`;
</script>

<script lang="ts">
	import { tick } from 'svelte';
	import { afterNavigate } from '$app/navigation';
	import CopyButton from '#lib/CopyButton.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let {
		facts,
		slug,
		linkable = false,
		limit = Infinity
	}: {
		facts: Line[];
		/** The country they are about, unless each fact names its own. */
		slug?: string;
		/** Give each fact an id. Only for a page with one country on it. */
		linkable?: boolean;
		/** Show this many, and the rest when the reader asks. */
		limit?: number;
	} = $props();

	let all = $state(false);
	let list: HTMLElement;

	// A search result may point at a fact that is still folded away.
	afterNavigate(async ({ to }) => {
		const place = Number(to?.url.hash.match(/^#fact-(\d+)$/)?.[1]);
		if (linkable && place >= limit && place < facts.length) {
			all = true;
			await tick();
			list.children[place].scrollIntoView();
		}
	});
	async function showAll() {
		all = true;
		await tick();
		(list.children[limit] as HTMLElement).focus();
	}
</script>

<ul bind:this={list}>
	{#each facts as fact, i (fact.text)}
		{const home = $derived(fact.country?.slug ?? slug)}
		<li
			class="card"
			id={linkable ? `fact-${i}` : undefined}
			hidden={!all && i >= limit}
			tabindex="-1"
		>
			{#if fact.country}
				<a class="eyebrow" href={localizeHref(`/countries/${fact.country.slug}`)}>
					{fact.country.name}
				</a>
			{/if}
			<p>{fact.text}</p>
			<a class="source" href={fact.source.url}>{fact.source.publisher}, {fact.source.title}</a>
			<div>
				<CopyButton text={withSource(fact)} label={m.copy()} />
				{#if home}
					<a class="btn" href={localizeHref(`/countries/${home}/share?fact=${fact.place}`)}>
						{m.share_make()}
					</a>
				{/if}
			</div>
		</li>
	{/each}
</ul>
{#if !all && facts.length > limit}
	<button class="btn more" onclick={showAll}>
		{m.search_show_all({ n: String(facts.length) })}
	</button>
{/if}

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.more {
		margin-block-start: 1.5rem;
	}
	li[hidden] {
		display: none;
	}
	li {
		display: flex;
		flex-direction: column;
		align-items: start;
		gap: 0.75rem;
		padding: 1.25rem;
	}
	p {
		font: 500 1.125rem / 1.45 var(--font-display);
	}
	div {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin-block-start: auto;
	}
	/* The fact a search result or a shared link points at. */
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>

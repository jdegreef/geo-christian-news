<script lang="ts">
	import { shortDate } from '#lib/dates.svelte.ts';
	import { getLocale } from '#lib/paraglide/runtime.js';
	import { type Hit, type Run } from '#lib/search.ts';
	import { placeName } from '#lib/types.ts';

	let { hit }: { hit: Hit } = $props();
	const history = $derived(hit.type === 'history');
</script>

{#snippet marked(runs: Run[])}
	{#each runs as run, i (i)}{#if run.mark}<mark>{run.text}</mark>{:else}{run.text}{/if}{/each}
{/snippet}

<!-- A page about no one country, or a country, is its own title; the rest say which country. -->
{#if hit.country && hit.type !== 'country'}
	<small>
		{placeName(hit.country, getLocale())}{#if hit.date}, {shortDate(
				hit.date
			)}{/if}{#if history && hit.title.length},
			{@render marked(hit.title)}{/if}
	</small>
{/if}
{#if hit.title.length && !history}<b>{@render marked(hit.title)}</b>{/if}
{#if hit.text.length}<span>{@render marked(hit.text)}</span>{/if}
{#if hit.publisher}<small>{hit.publisher}</small>{/if}

<style>
	small,
	b,
	span {
		display: block;
	}
	small {
		font-size: var(--fs-small);
		line-height: 1.5;
		color: var(--muted);
	}
	mark {
		background: color-mix(in srgb, var(--gold) 30%, transparent);
		color: inherit;
		border-radius: 3px;
		padding-inline: 0.1em;
	}
</style>

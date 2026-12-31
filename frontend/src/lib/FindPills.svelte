<script lang="ts">
	import Pills from '#lib/Pills.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { plain } from '#lib/search.ts';

	/** A long row of countries to choose from, with a box that narrows it as the reader types. */
	let {
		label,
		items,
		folded = false
	}: {
		label: string;
		items: { key: string; text: string; href: string; on: boolean }[];
		/** Keep the countries folded away until the reader types or opens them. */
		folded?: boolean;
	} = $props();

	let find = $state('');
	const found = $derived(items.filter(({ text }) => plain(text).includes(plain(find.trim()))));
</script>

<input
	type="search"
	class="field"
	aria-label={m.follow_find()}
	placeholder={m.follow_find()}
	autocomplete="off"
	bind:value={find}
/>
<p class="small" role="status">{found.length ? '' : m.follow_none_found()}</p>
{#if folded}
	<details open={!!find.trim()}>
		<summary>{m.see_countries()}</summary>
		<Pills {label} items={found} />
	</details>
{:else}
	<Pills {label} items={found} />
{/if}

<style>
	.field {
		width: 100%;
		max-width: 24rem;
	}
	summary {
		padding-block: 0.6rem;
		font-weight: 600;
		cursor: pointer;
	}
	p {
		margin-block: 0.4rem;
	}
</style>

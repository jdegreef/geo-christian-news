<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Named } from '#lib/types.ts';

	/** Tick boxes for every country, by part of the world. They work in a plain form too. */
	let {
		regions,
		chosen = $bindable(),
		onchange
	}: {
		regions: { slug: string; name: string; countries: Named[] }[];
		chosen: string[];
		onchange?: () => void;
	} = $props();

	const plain = (text: string) =>
		text
			.normalize('NFD')
			.replace(/\p{Diacritic}/gu, '')
			.toLowerCase();
	let find = $state('');
	const wanted = $derived(plain(find.trim()));
	const matches = (country: Named) => plain(country.name).includes(wanted);
	const none = $derived(wanted && !regions.some((region) => region.countries.some(matches)));
	const count = (region: { countries: Named[] }) =>
		region.countries.filter(({ slug }) => chosen.includes(slug)).length;
	// Enter in this box would send the whole form.
	const onkeydown = (event: KeyboardEvent) => event.key === 'Enter' && event.preventDefault();
</script>

<div class="picker">
	<input
		type="search"
		class="field"
		aria-label={m.follow_find()}
		placeholder={m.follow_find()}
		autocomplete="off"
		bind:value={find}
		{onkeydown}
	/>
	<p class="small" role="status">{none ? m.follow_none_found() : ''}</p>
	{#each regions as region (region.slug)}
		<!-- Hidden, not taken away: a chosen country must stay in the form. -->
		<details open={!!wanted} hidden={!!wanted && !region.countries.some(matches)}>
			<summary>
				{region.name}
				{#if count(region)}<span class="count">{count(region)}</span>{/if}
			</summary>
			<div class="countries">
				{#each region.countries as country (country.slug)}
					<label hidden={!!wanted && !matches(country)}>
						<input type="checkbox" name="c" value={country.slug} bind:group={chosen} {onchange} />
						{country.name}
					</label>
				{/each}
			</div>
		</details>
	{/each}
</div>

<style>
	.picker > .field {
		width: 100%;
		max-width: 24rem;
	}
	details {
		border-block-end: 1px solid var(--border);
	}
	[hidden] {
		display: none;
	}
	summary {
		padding-block: 0.7rem;
		font-weight: 600;
		cursor: pointer;
	}
	.count {
		display: inline-block;
		min-width: 1.6em;
		margin-inline-start: 0.4rem;
		padding-inline: 0.4em;
		border-radius: var(--radius-pill);
		background: var(--accent-soft);
		color: var(--accent);
		font-size: var(--fs-small);
		text-align: center;
	}
	.countries {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(13rem, 100%), 1fr));
		padding-block-end: 0.75rem;
	}
	label {
		display: flex;
		align-items: center;
		gap: 0.6rem;
		min-height: 44px;
		cursor: pointer;
	}
	label[hidden] {
		display: none;
	}
	label input {
		width: 1.15rem;
		height: 1.15rem;
		flex: none;
	}
</style>

<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { figure, type CountryCard } from '#lib/types.ts';

	let { countries }: { countries: CountryCard[] } = $props();
</script>

<ul>
	{#each countries as country (country.slug)}
		{const share = $derived(figure(country.figures, 'christian_share', 2020))}
		<li class="card">
			<h3><a href={localizeHref(`/countries/${country.slug}`)}>{country.name}</a></h3>
			{#if country.headline}<p class="muted">{country.headline}</p>{/if}
			{#if share}
				<p class="share small">
					<span class="track"><span style:width="{share.value}%"></span></span>
					{m.christian_share_short({ n: share.value, year: String(share.year) })}
				</p>
			{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(13rem, 100%), 1fr));
		gap: 1rem;
	}
	li {
		position: relative;
		display: flex;
		flex-direction: column;
		gap: 0.4rem;
		padding: 1.25rem;
		transition:
			border-color var(--duration-fast),
			box-shadow var(--duration-fast);
	}
	li:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
	}
	a {
		color: var(--text);
	}
	/* The whole card is the link. */
	a::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: var(--radius-card);
	}
	a:focus-visible {
		outline: none;
	}
	a:focus-visible::after {
		outline: 2px solid var(--accent);
		outline-offset: 2px;
	}
	.share {
		margin-block-start: auto;
		padding-block-start: 0.6rem;
	}
	.track {
		display: block;
		height: 6px;
		margin-block-end: 0.4rem;
		border-radius: var(--radius-pill);
		background: var(--surface-2);
		overflow: hidden;
	}
	.track span {
		display: block;
		height: 100%;
		background: var(--bar-strong);
	}
</style>

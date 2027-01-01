<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale } from '#lib/paraglide/runtime.js';

	/** What a score is made of. With two countries, a pair of bars for each part. */
	let { countries }: { countries: { name: string; parts: number[] }[] } = $props();

	/** The most that one part can score. */
	const MOST = 16.7;
	const NAMES = [
		m.persecution_part_private,
		m.persecution_part_family,
		m.persecution_part_community,
		m.persecution_part_national,
		m.persecution_part_church,
		m.persecution_part_violence
	];
	const number = new Intl.NumberFormat(getLocale(), { minimumFractionDigits: 1 });
</script>

<ul class="parts">
	{#each NAMES as name, i (name)}
		<li>
			<h3>{name()}</h3>
			{#each countries as country, which (country.name)}
				<p>
					{#if countries.length > 1}<span class="who small">{country.name}</span>{/if}
					<span data-chart class="bar">
						<span data-which={which} style:width="{(country.parts[i] / MOST) * 100}%"></span>
					</span>
					<b>{number.format(country.parts[i])}</b>
				</p>
			{/each}
		</li>
	{/each}
</ul>

<style>
	.parts {
		display: grid;
		gap: 0.9rem;
		max-width: 46rem;
	}
	h3 {
		font: 600 var(--fs-body) / 1.4 var(--font-sans);
	}
	p {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		max-width: none;
	}
	.who {
		flex: 0 0 8rem;
		overflow-wrap: break-word;
	}
	.bar {
		flex: 1;
		height: 0.65rem;
		border-radius: var(--radius-pill);
		background: var(--surface-2);
		overflow: hidden;
	}
	.bar span {
		display: block;
		height: 100%;
		background: var(--bar-strong);
	}
	.bar span[data-which='1'] {
		background: var(--gold);
	}
	b {
		flex: 0 0 2.5rem;
		text-align: end;
	}
</style>

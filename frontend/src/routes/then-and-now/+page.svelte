<script lang="ts">
	import { page } from '$app/state';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import RegionBars from '#lib/RegionBars.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let { data: loaded } = $props();
	const data = $derived(loaded.data);
	const by = $derived(page.url.searchParams.get('by') === 'christians' ? 'christians' : 'share');
	const plain = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.then_title()} description={m.then_intro()} listed={false} />
<div class="section col">
	<h1>{m.then_title()}</h1>
	<p class="muted intro">{m.then_intro()}</p>
	<Pills
		label={m.then_choose()}
		items={[
			{ key: 'share', text: m.then_share(), href: '?by=share', on: by === 'share' },
			{ key: 'christians', text: m.then_count(), href: '?by=christians', on: by === 'christians' }
		]}
	/>
	<div class="bars"><RegionBars {data} {by} /></div>
	<p class="small muted care">{m.then_care()}</p>
	<SourceLine sources={data.sources} />
	<p class="small muted">{m.sources_note()}</p>
</div>
<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.then_countries()}</h2>
				<p class="muted">{m.then_countries_intro()}</p>
			</div>
		</div>
		<ul>
			{#each data.countries as country (country.slug)}
				<li>
					<a href={localizeHref(`/then-and-now/${country.slug}`)}>{country.name}</a>
					{#if country.share !== null}
						<span class="small muted">
							{m.christian_share_short({
								n: plain.format(country.share),
								year: String(data.now)
							})}
						</span>
					{/if}
				</li>
			{/each}
		</ul>
	</div>
</section>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	.bars {
		max-width: 46rem;
		margin-block: 1.75rem 1rem;
	}
	h2 + p {
		margin-block-start: 0.6rem;
	}
	.care {
		margin-block-end: 0.5rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(15rem, 100%), 1fr));
		column-gap: 2rem;
	}
	li {
		padding-block: 0.6rem;
		border-block-start: 1px solid var(--border);
	}
	li a {
		display: block;
		font-weight: 600;
	}
</style>

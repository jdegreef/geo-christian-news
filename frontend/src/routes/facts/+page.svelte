<script lang="ts">
	import { page } from '$app/state';
	import CopyButton from '#lib/CopyButton.svelte';
	import FactList, { withSource } from '#lib/FactList.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const chosen = $derived(
		data.countries.find((c) => c.slug === page.url.searchParams.get('country'))
	);
	const pills = $derived([
		{ key: '', text: m.facts_all(), href: localizeHref('/facts'), on: !chosen },
		...data.countries.map((c) => ({
			key: c.slug,
			text: c.name,
			href: localizeHref(`/facts?country=${c.slug}`),
			on: c === chosen
		}))
	]);
</script>

<PageHead
	title={m.facts_title()}
	description={m.facts_page_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
<div class="section col">
	<h1>{m.facts_title()}</h1>
	<p class="muted intro">{m.facts_page_intro()}</p>
	<p class="moment">
		<a href={localizeHref('/mission-moment')}>{m.moment()}</a>
		<span class="muted">{m.moment_intro()}</span>
	</p>
	<Pills label={m.facts_filter()} items={pills} />
	{#each chosen ? [chosen] : data.countries as country (country.slug)}
		<section>
			<div class="section-head">
				<div>
					<h2>{country.name}</h2>
					<a class="small" href={localizeHref(`/countries/${country.slug}`)}>
						{m.about_country({ name: country.name })}
					</a>
					<a class="small pack" href={localizeHref(`/countries/${country.slug}/pack`)}>
						{m.pack_get()}
					</a>
				</div>
				<div>
					<CopyButton
						text={country.facts.map(withSource).join('\n\n')}
						label={m.facts_copy_all({ n: country.facts.length })}
					/>
				</div>
			</div>
			<FactList facts={country.facts} slug={country.slug} />
		</section>
	{/each}
</div>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	.moment {
		margin-block-end: 1.5rem;
	}
	.moment a {
		margin-inline-end: 0.4rem;
		font-weight: 600;
	}
	.pack {
		margin-inline-start: 1rem;
	}
	section {
		margin-block-start: 2.5rem;
	}
</style>

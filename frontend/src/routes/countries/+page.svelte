<script lang="ts">
	import CountryCards from '#lib/CountryCards.svelte';
	import OtherPlaces from '#lib/OtherPlaces.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();

	const ways = {
		region: { name: m.browse_region, note: m.browse_region_note },
		tradition: { name: m.browse_tradition, note: m.browse_tradition_note },
		size: { name: m.browse_size, note: m.browse_size_note },
		need: { name: m.browse_need, note: m.browse_need_note }
	};
	type Way = keyof typeof ways;
	/** The name of each group. A region brings its own. */
	const names: Record<Exclude<Way, 'region'>, Record<string, () => string>> = {
		tradition: {
			catholic: m.browse_catholic,
			protestant: m.browse_protestant,
			orthodox: m.browse_orthodox,
			unknown: m.browse_unknown_tradition
		},
		size: {
			0: m.browse_size_100,
			1: m.browse_size_50,
			2: m.browse_size_10,
			3: m.browse_size_1,
			4: m.browse_size_0,
			unknown: m.browse_unknown_size
		},
		need: {
			3: m.needs_three,
			2: m.needs_two,
			1: m.needs_one,
			0: m.needs_none,
			unknown: m.needs_unknown
		}
	};
	const pills = $derived([
		{ key: 'all', text: m.browse_all(), href: localizeHref('/countries'), on: !data.by },
		...(Object.keys(ways) as Way[]).map((way) => ({
			key: way,
			text: ways[way].name(),
			href: localizeHref(`/countries?by=${way}`),
			on: way === data.by
		}))
	]);
</script>

<PageHead
	title={m.nav_countries()}
	description={m.countries_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
<section class="section">
	<div class="col">
		<h1>{m.nav_countries()}</h1>
		<p class="muted intro">{m.countries_intro()}</p>
		<Pills label={m.browse_choose()} items={pills} />
		{#if data.by}
			{const by = $derived(data.by)}
			<p class="note">{ways[by].note()}</p>
			{#if by === 'need'}
				<p><a href={localizeHref('/needs')}>{m.browse_need_map()}</a></p>
			{/if}
			<ul class="groups">
				{#each data.groups as group (group.key)}
					<li class="card">
						<h2>
							{#if by === 'region'}
								<a href={localizeHref(`/regions/${group.key}`)}>{group.name}</a>
							{:else}
								{names[by][group.key]()}
							{/if}
						</h2>
						<p class="small muted">{m.browse_count({ n: group.places.length })}</p>
						{#if group.places.some((place) => place.has_page)}
							<ul class="pages">
								{#each group.places.filter((place) => place.has_page) as place (place.slug)}
									<li>
										<a class="btn" href={localizeHref(`/countries/${place.slug}`)}>{place.name}</a>
									</li>
								{/each}
							</ul>
						{/if}
						<OtherPlaces
							label={m.browse_others()}
							places={group.places.filter((place) => !place.has_page)}
						/>
					</li>
				{/each}
			</ul>
			{#if data.sources.length}
				<p class="small muted">
					{m.source()}:
					{#each data.sources as source, i (source.key)}
						{i ? '; ' : ''}<a class="source" href={source.url}>
							{source.publisher}, {source.title}
						</a>
					{/each}
				</p>
				{#if by !== 'need'}<p class="small muted">{m.sources_note()}</p>{/if}
			{:else}
				<p class="small muted">{m.region_borders()}</p>
			{/if}
		{:else}
			<div class="cards"><CountryCards countries={data.countries} heading="h2" /></div>
		{/if}
	</div>
</section>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	.note {
		margin-block: 1.25rem 0.5rem;
	}
	.cards {
		margin-block-start: 2rem;
	}
	.groups {
		columns: 2 26rem;
		column-gap: 1.25rem;
		margin-block: 1.75rem;
	}
	.groups > li {
		display: grid;
		gap: 0.6rem;
		margin-block-end: 1.25rem;
		padding: 1.25rem;
		break-inside: avoid;
	}
	h2 {
		font-size: var(--fs-h3);
	}
	.pages {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
</style>

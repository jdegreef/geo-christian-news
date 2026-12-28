<script lang="ts">
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const plain = $derived(new Intl.NumberFormat(getLocale()));
</script>

<PageHead title={m.good_title()} description={m.good_intro()} listed={false} />
<div class="section col">
	<div class="section-head">
		<div>
			<h1>{m.good_title()}</h1>
			<p class="muted">{m.good_intro()}</p>
		</div>
	</div>
	{#if data.stories.length}
		<StoryList stories={data.stories} places heading="h2" />
	{:else}
		<p>{m.news_none()}</p>
	{/if}
</div>

<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.good_growth()}</h2>
				<p class="muted">{m.good_growth_note()}</p>
			</div>
			<a href={localizeHref('/rankings')}>{m.good_growth_all()}</a>
		</div>
		<ol>
			{#each data.growth as { slug, name, value, hasPage } (slug)}
				<li>
					{#if hasPage}<a href={localizeHref(`/countries/${slug}`)}>{name}</a>
					{:else}<span>{name}</span>{/if}
					<b>{m.rank_growth_value({ n: plain.format(value) })}</b>
				</li>
			{/each}
		</ol>
		<p class="small">
			<a class="source" href={data.source.url}>{data.source.publisher}, {data.source.title}</a>
		</p>
	</div>
</section>
<NewsMore />

<style>
	ol {
		columns: 18rem;
		column-gap: 3rem;
		margin-block-end: 1.25rem;
	}
	li {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		break-inside: avoid;
		padding-block: 0.65rem;
		border-block-end: 1px solid var(--border);
	}
	li a {
		font-weight: 600;
	}
</style>

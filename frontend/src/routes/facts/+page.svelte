<script lang="ts">
	import { tick } from 'svelte';
	import { afterNavigate } from '$app/navigation';
	import CopyButton from '#lib/CopyButton.svelte';
	import FindPills from '#lib/FindPills.svelte';
	import FactList, { withSource } from '#lib/FactList.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { hasSection } from '#lib/languages.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import type { Named } from '#lib/types.ts';

	/** A topic can have over a hundred facts, so it shows this many at a time. */
	const STEP = 12;

	let { data } = $props();
	const chosen = $derived(data.country ?? data.topic);
	const choices = $derived(
		[
			{ key: 'country', label: m.facts_filter(), all: data.countries, now: data.country },
			{ key: 'topic', label: m.facts_topics(), all: data.topics, now: data.topic }
		].filter(({ all }) => all.length)
	);
	const pills = (key: string, all: Named[], now?: Named) =>
		all.map(({ slug, name }) => ({
			key: slug,
			text: name,
			href: localizeHref(`/facts?${key}=${slug}`),
			on: slug === now?.slug
		}));

	let open = $state<Record<string, boolean>>({});
	let heading = $state<HTMLElement>();
	// A choice folds the lists away again and takes the reader to its facts.
	afterNavigate(async ({ from, to }) => {
		if (from?.route.id !== to?.route.id || !Object.values(open).includes(true)) return;
		open = {};
		await tick();
		heading?.scrollIntoView();
		heading?.focus({ preventScroll: true });
	});
</script>

<PageHead title={m.facts_title()} description={m.facts_page_intro()} listed={false} />
<div class="section col">
	<h1>{m.facts_title()}</h1>
	<p class="muted intro">{m.facts_page_intro()}</p>
	<p class="moment">
		<a href={localizeHref('/mission-moment')}>{m.moment()}</a>
		<span class="muted">{m.moment_intro()}</span>
	</p>
	{#if hasSection('/facts/library', getLocale())}
		<p class="moment">
			<a href={localizeHref('/facts/library')}>{m.library_title()}</a>
			<span class="muted">{m.library_intro()}</span>
		</p>
	{/if}
	<div class="choices">
		{#each choices as { key, label, all, now } (key)}
			<details class="card" bind:open={open[key]}>
				<summary>{label}</summary>
				<div class="list">
					{#if key === 'country'}
						<FindPills {label} items={pills(key, all, now)} />
					{:else}
						<Pills {label} items={pills(key, all, now)} />
					{/if}
				</div>
			</details>
		{/each}
	</div>
	{#if data.facts.length}
		<section>
			<div class="section-head">
				<div>
					<h2 bind:this={heading} tabindex="-1">{chosen?.name ?? m.facts_today()}</h2>
					{#if data.country}
						{const { slug, name } = $derived(data.country)}
						<p class="small links">
							<a href={localizeHref(`/countries/${slug}`)}>{m.about_country({ name })}</a>
							<a href={localizeHref(`/countries/${slug}/pack`)}>{m.pack_get()}</a>
							<a href={localizeHref('/facts')}>{m.facts_today()}</a>
						</p>
					{:else if data.topic}
						<p class="small links">
							<a href={localizeHref(`/topics/${data.topic.slug}`)}>{m.facts_topic_page()}</a>
							<a href={localizeHref('/facts')}>{m.facts_today()}</a>
						</p>
					{:else}
						<p class="muted">{m.facts_today_note()}</p>
					{/if}
				</div>
				{#if chosen}
					<div>
						<CopyButton
							text={data.facts.map(withSource).join('\n\n')}
							label={m.facts_copy_all({ n: data.facts.length })}
						/>
					</div>
				{/if}
			</div>
			{#key chosen?.slug}
				<FactList
					facts={data.facts}
					slug={data.country?.slug}
					limit={data.topic ? STEP : undefined}
					step={STEP}
				/>
			{/key}
		</section>
	{/if}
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
	.choices {
		display: grid;
		gap: 0.75rem;
	}
	summary {
		padding: 0.75rem 1.25rem;
		font-weight: 600;
		cursor: pointer;
	}
	.list {
		padding: 0.25rem 1.25rem 1.25rem;
	}
	.links {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1rem;
	}
	section {
		margin-block-start: 2.5rem;
	}
</style>

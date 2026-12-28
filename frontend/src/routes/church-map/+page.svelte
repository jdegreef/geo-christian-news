<script lang="ts">
	import { afterNavigate, goto } from '$app/navigation';
	import ChurchMap from '#lib/ChurchMap.svelte';
	import CopyButton from '#lib/CopyButton.svelte';
	import CountryPicker from '#lib/CountryPicker.svelte';
	import DownloadButton from '#lib/DownloadButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { shortDate } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_URL } from '#lib/site.ts';
	import { churchMapPicture } from '#lib/slides/church-map.ts';

	let { data } = $props();
	const all = $derived(data.regions.flatMap((region) => region.countries));

	// What the reader has marked. The address follows a moment later, and the rest of the page
	// with it.
	// svelte-ignore state_referenced_locally
	let chosen = $state(data.chosen.map(({ slug }) => slug));
	// svelte-ignore state_referenced_locally
	let name = $state(data.name);
	let timer: ReturnType<typeof setTimeout> | undefined;
	let marking = false;
	afterNavigate(() => {
		if (!marking) {
			chosen = data.chosen.map(({ slug }) => slug);
			name = data.name;
		}
		marking = false;
	});

	const marked = $derived(all.filter(({ slug }) => chosen.includes(slug)));
	const title = $derived(
		name.trim() ? m.churchmap_heading({ name: name.trim() }) : m.churchmap_heading_none()
	);
	const address = $derived.by(() => {
		const params = new URLSearchParams();
		if (name.trim()) params.set('name', name.trim());
		for (const { slug } of marked) params.append('c', slug);
		return `${localizeHref('/church-map')}${params.size ? `?${params}` : ''}`;
	});
	function update() {
		clearTimeout(timer);
		timer = setTimeout(() => {
			marking = true;
			goto(address, { replace: true, reset: false });
		}, 300);
	}
	function toggle(slug: string) {
		chosen = chosen.includes(slug) ? chosen.filter((s) => s !== slug) : [...chosen, slug];
		update();
	}
</script>

<PageHead title={m.churchmap_title()} description={m.churchmap_intro()} listed={false} />
<div class="section col">
	{#if marked.length}
		<h1>{title}</h1>
	{:else}
		<h1>{m.churchmap_title()}</h1>
		<p class="lead">{m.churchmap_intro()}</p>
	{/if}
	<div class="map">
		<ChurchMap
			countries={all}
			{chosen}
			{toggle}
			label={marked.length
				? m.churchmap_alt({ names: marked.map((c) => c.name).join(', ') })
				: m.map_title()}
		/>
	</div>
	{#if marked.length}
		<ul class="marked">
			{#each marked as country (country.slug)}
				<li>
					{country.name}
					<button
						type="button"
						class="no-print"
						aria-label={m.churchmap_remove({ name: country.name })}
						onclick={() => toggle(country.slug)}
					>
						×
					</button>
				</li>
			{/each}
		</ul>
		<div class="actions no-print">
			<DownloadButton
				label={m.churchmap_picture()}
				file="church-map.png"
				make={() => churchMapPicture(title, marked)}
			/>
			<CopyButton text={SITE_URL + address} label={m.churchmap_link()} />
			<button class="btn" onclick={() => print()}>{m.print()}</button>
		</div>
		<p class="small muted no-print">{m.churchmap_care()}</p>
	{:else}
		<p class="muted">{m.churchmap_start()}</p>
	{/if}

	<form class="no-print" action={localizeHref('/church-map')} oninput={update}>
		<label class="name" for="church-name">{m.churchmap_name()}</label>
		<input
			id="church-name"
			class="field"
			name="name"
			maxlength="60"
			autocomplete="organization"
			bind:value={name}
		/>
		<h2>{m.churchmap_countries()}</h2>
		<CountryPicker regions={data.regions} bind:chosen />
		<noscript><button class="btn btn-solid">{m.churchmap_show()}</button></noscript>
	</form>

	{#if data.prayers.length}
		<section>
			<h2>{m.churchmap_pray()}</h2>
			<ul class="prayers">
				{#each data.prayers as prayer (prayer.slug)}
					<li class="card">
						<h3>
							{#if prayer.has_page}
								<a href={localizeHref(`/countries/${prayer.slug}`)}>{prayer.name}</a>
							{:else}
								{prayer.name}
							{/if}
						</h3>
						<p class="about">{prayer.title}</p>
						<p>{prayer.text}</p>
					</li>
				{/each}
			</ul>
		</section>
	{/if}
	{#if data.stories.length}
		<section>
			<h2>{m.churchmap_news()}</h2>
			<ul>
				{#each data.stories as story (story.key)}
					<li class="story">
						<a href={localizeHref(`/news/${story.key}`)}>{story.headline}</a>
						<span class="small muted">{shortDate(story.date)}</span>
					</li>
				{/each}
			</ul>
		</section>
	{/if}
</div>

<style>
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.map {
		margin-block: 1.75rem 1rem;
	}
	.marked,
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
	}
	.marked li {
		display: inline-flex;
		align-items: center;
		min-height: 44px;
		padding-inline: 1rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-pill);
		background: var(--surface);
		font-weight: 600;
	}
	.marked li:has(button) {
		padding-inline-end: 0;
	}
	.marked button {
		width: 44px;
		height: 44px;
		border: 0;
		background: none;
		color: var(--muted);
		font: 400 1.25rem / 1 var(--font-sans);
		cursor: pointer;
	}
	.actions {
		gap: 0.75rem;
		margin-block: 1.5rem 1rem;
	}
	form,
	section {
		margin-block-start: 3rem;
	}
	.name {
		display: block;
		margin-block-end: 0.4rem;
		font-weight: 600;
	}
	.field {
		width: 100%;
		max-width: 24rem;
	}
	h2 {
		margin-block: 0 1rem;
	}
	form h2 {
		margin-block-start: 1.75rem;
	}
	.prayers {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.prayers li {
		padding: 1.25rem;
	}
	.prayers h3 a {
		color: inherit;
		text-decoration: underline;
		text-decoration-color: var(--border-strong);
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}
	.about {
		margin-block: 0.25rem 0.4rem;
		font-weight: 600;
	}
	.story {
		padding-block: 0.6rem;
		border-block-start: 1px solid var(--border);
	}
	.story span {
		display: block;
	}
</style>

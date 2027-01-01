<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import LinkCards from '#lib/LinkCards.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import Pills from '#lib/Pills.svelte';
	import References from '#lib/References.svelte';
	import BigNumbers from '#lib/persecution/BigNumbers.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';
	import type { Passage } from '#lib/types.ts';

	let { data } = $props();
	const subject = $derived(data.subject);
	const references = $derived(
		numbered(
			[
				...subject.sections.flatMap(({ passages }) => passages),
				subject.others,
				subject.thanks
			].flatMap(({ sources }) => sources)
		)
	);
	const timelines = $derived(
		subject.timelines.map(({ key, title, summary }) => ({
			path: `/news/timelines/${key}`,
			label: m.timelines_title(),
			title,
			summary
		}))
	);
	const pills = $derived(
		subject.subjects.map(({ key, title }) => ({
			key,
			text: title,
			href: localizeHref(`/persecution/${key}`),
			on: key === subject.key
		}))
	);
</script>

{#snippet passage({ text, sources }: Passage)}
	<p><Linked words={text} /><Cite {sources} {references} /></p>
{/snippet}

{#snippet opening()}
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{subject.title}</h1>
	<p class="lead">{subject.summary}</p>
{/snippet}

<PageHead
	title={subject.title}
	description={subject.summary}
	listed={subject.finished}
	photo={subject.photo}
/>

{#if subject.photo}
	<PhotoHero photos={[subject.photo]} folder="{PHOTOS}/{subject.photo.folder}" children={opening} />
{:else}
	<section class="section band"><div class="col">{@render opening()}</div></section>
{/if}

{#if subject.figures.length}
	<section class="figures">
		<div class="col">
			<h2 class="unseen">{m.persecution_figures()}</h2>
			<BigNumbers figures={subject.figures} />
		</div>
	</section>
{/if}

<div class="body section col">
	<article>
		{#each subject.sections as section (section.title)}
			<section>
				<h2>{section.title}</h2>
				{#each section.passages as part, i (i)}{@render passage(part)}{/each}
			</section>
		{/each}
		<section class="others">
			<h2>{m.persecution_others()}</h2>
			{@render passage(subject.others)}
		</section>
	</article>
	<aside>
		<section class="card" id="pray">
			<h2>{m.nav_pray()}</h2>
			<ul>
				{#each subject.pray as prayer (prayer)}<li>{prayer}</li>{/each}
			</ul>
		</section>
		<section class="card">
			<h2>{m.persecution_thanks()}</h2>
			{@render passage(subject.thanks)}
		</section>
		<section class="card">
			<h2>{m.persecution_act()}</h2>
			<p>{subject.act}</p>
		</section>
		{#if subject.countries.length}
			<section class="card">
				<h2>{m.persecution_places()}</h2>
				<ul class="places">
					{#each subject.countries as { slug, name, score, has_page } (slug)}
						<li>
							{#if score !== null}
								<a href={localizeHref(`/persecution/countries/${slug}`)}>{name}</a>
							{:else if has_page}
								<a href={localizeHref(`/countries/${slug}`)}>{name}</a>
							{:else}
								{name}
							{/if}
						</li>
					{/each}
				</ul>
			</section>
		{/if}
	</aside>
</div>

<div class="references col"><References {references} /></div>

{#if subject.articles.length || subject.guides.length || timelines.length}
	<section class="section band">
		<div class="col">
			<div class="section-head"><h2>{m.persecution_more()}</h2></div>
			{#if subject.guides.length}<PictureCards guides={subject.guides} />{/if}
			{#if subject.articles.length}
				<PictureCards guides={subject.articles} under="/articles" />
			{/if}
			{#if timelines.length}<LinkCards cards={timelines} />{/if}
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head"><h2>{m.persecution_other_pages()}</h2></div>
		<Pills label={m.persecution_other_pages()} items={pills} />
		<p class="safe small muted">{m.persecution_safe()}</p>
	</div>
</section>

<style>
	.eyebrow a {
		color: inherit;
	}
	.figures {
		padding-block-start: clamp(2.5rem, 5vw, 4rem);
	}
	.body {
		display: grid;
		gap: 3rem clamp(2.5rem, 6vw, 5rem);
		padding-block-end: 2rem;
	}
	article section + section {
		margin-block-start: 2.5rem;
	}
	article p {
		margin-block-start: 0.9rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.others {
		padding-inline-start: 1.25rem;
		border-inline-start: 3px solid var(--gold);
	}
	aside {
		display: grid;
		align-content: start;
		gap: 1rem;
	}
	aside .card {
		padding: 1.25rem 1.4rem 1.4rem;
	}
	aside h2 {
		margin-block-end: 0.6rem;
		font-size: var(--fs-h3);
	}
	#pray {
		background: var(--accent-soft);
		border-color: var(--accent-soft-border);
	}
	#pray li + li {
		margin-block-start: 0.75rem;
		padding-block-start: 0.75rem;
		border-block-start: 1px solid var(--accent-soft-border);
	}
	.places {
		display: flex;
		flex-wrap: wrap;
		gap: 0 1.1rem;
	}
	.places a {
		display: inline-block;
		padding-block: 0.4rem;
	}
	.references {
		padding-block-end: clamp(3rem, 6vw, 5rem);
	}
	.band .col {
		display: grid;
		gap: 1.25rem;
	}
	.safe {
		margin-block-start: 2rem;
	}
	@media (min-width: 900px) {
		.body {
			grid-template-columns: minmax(0, 1fr) 21rem;
		}
	}
</style>

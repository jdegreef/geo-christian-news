<script lang="ts">
	import BarChart from '#lib/BarChart.svelte';
	import Cite from '#lib/Cite.svelte';
	import Contents from '#lib/Contents.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import Picture from '#lib/Picture.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import References from '#lib/References.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';
	import type { GuideCard } from '#lib/types.ts';

	let { data } = $props();
	const guide = $derived(data.guide);
	const label = $derived(
		{
			start: m.guides_start,
			tradition: m.guides_traditions,
			question: m.guides_questions,
			practical: m.guides_practical,
			stories: m.guides_stories,
			headline: m.behind_title
		}[guide.kind]()
	);
	const references = $derived(
		numbered(
			guide.sections.flatMap((s) => [
				...s.passages.flatMap((p) => p.sources),
				...(s.chart ? [s.chart.source] : [])
			])
		)
	);
	const parts = $derived([
		...guide.sections.map(({ title }, i) => ({ id: `part-${i}`, title })),
		{ id: 'references', title: m.history_references() }
	]);

	// The newcomer's guide leads on to every kind, any other to more of its own.
	const more = (kind: GuideCard['kind']) =>
		[kind, 'start'].includes(guide.kind) ? data.others.filter((g) => g.kind === kind) : [];
	const traditions = $derived(more('tradition'));
	const questions = $derived(more('question'));
	const stories = $derived(more('stories'));
	const news = $derived(guide.kind === 'headline');
</script>

{#snippet words()}
	<p class="eyebrow">{label}</p>
	<h1>{guide.title}</h1>
	<p class="lead">{guide.summary}</p>
{/snippet}

<PageHead
	title={guide.title}
	description={guide.summary}
	listed={guide.finished}
	photo={guide.photo}
/>

{#if guide.photo}
	<PhotoHero photos={[guide.photo]} folder="{PHOTOS}/{guide.photo.folder}" children={words} />
{:else}
	<section class="section band"><div class="col plain">{@render words()}</div></section>
{/if}

<div class="section col layout">
	<Contents {parts} />

	<article>
		{#each guide.sections as section, i (i)}
			<section id="part-{i}" class="words">
				<h2>{section.title}</h2>
				{#if section.photo}<Picture photo={section.photo} />{/if}
				{#each section.passages as passage (passage)}
					{#if passage.name.length}
						<h3><Linked words={passage.name} /></h3>
						{#if passage.when}<p class="when muted">{passage.when}</p>{/if}
					{/if}
					<p><Linked words={passage.text} /><Cite sources={passage.sources} {references} /></p>
				{/each}
				{#if section.chart}
					<figure class="card">
						<figcaption>
							<b>{section.chart.title}</b><Cite sources={[section.chart.source]} {references} />
						</figcaption>
						<BarChart chart={section.chart} />
					</figure>
				{/if}
			</section>
		{/each}

		<References {references} />
	</article>
</div>

<section class="section band">
	<div class="col more">
		{#if data.stories.length}
			<div>
				<h2>{m.behind_stories()}</h2>
				<StoryList stories={data.stories} places />
			</div>
		{/if}
		{#if news}
			<div>
				<h2>{m.behind_more()}</h2>
				<PictureCards guides={data.others.filter((g) => g.kind === 'headline')} />
			</div>
		{/if}
		{#if traditions.length}
			<div>
				<h2>{guide.kind === 'start' ? m.guides_traditions() : m.guides_more_traditions()}</h2>
				<ul>
					{#each traditions as { key, title } (key)}
						<li><a class="btn" href={localizeHref(`/guides/${key}`)}>{title}</a></li>
					{/each}
				</ul>
			</div>
		{/if}
		{#if questions.length}
			<div>
				<h2>{guide.kind === 'start' ? m.guides_questions() : m.guides_more_questions()}</h2>
				<PictureCards guides={questions} />
			</div>
		{/if}
		{#if stories.length}
			<div>
				<h2>{guide.kind === 'start' ? m.guides_stories() : m.guides_more_stories()}</h2>
				<ul>
					{#each stories as { key, title } (key)}
						<li><a class="btn" href={localizeHref(`/guides/${key}`)}>{title}</a></li>
					{/each}
				</ul>
			</div>
		{/if}
		<p>
			{#if news}
				<a href={localizeHref('/news/behind')}>{m.behind_all()}</a>
			{:else}
				<a href={localizeHref('/guides')}>{m.guides_all()}</a>
			{/if}
		</p>
	</div>
</section>

<style>
	.plain .lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.layout {
		display: grid;
		gap: 2.5rem;
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 14rem minmax(0, 44rem);
			gap: 4rem;
		}
	}
	article > :global(* + *) {
		margin-block-start: 3.25rem;
	}
	/* Keeps a photo at the side inside its own part. */
	.words {
		display: flow-root;
	}
	.words p {
		margin-block-start: 1rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.words h3 {
		margin-block-start: 2.25rem;
	}
	.words .when {
		margin-block-start: 0.15rem;
		font-size: var(--fs-small);
	}
	.words .when + p {
		margin-block-start: 0.5rem;
	}
	figure {
		margin-block-start: 1.75rem;
		padding: 1.25rem 1.5rem;
	}
	figcaption {
		margin-block-end: 0.5rem;
	}
	.more {
		display: grid;
		gap: 3rem;
	}
	.more h2 {
		margin-block-end: 1.25rem;
	}
	.more ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
	}
</style>

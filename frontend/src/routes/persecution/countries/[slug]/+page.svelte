<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import References from '#lib/References.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import Parts from '#lib/persecution/Parts.svelte';
	import Ranks from '#lib/persecution/Ranks.svelte';
	import { GOVERNMENT } from '#lib/freedom.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';

	let { data } = $props();
	const profile = $derived(data.profile);
	const references = $derived(numbered(profile.text.flatMap(({ sources }) => sources)));
	const title = $derived(m.persecution_in({ name: profile.name }));
	const href = (slug: string) => localizeHref(`/persecution/countries/${slug}`);
</script>

<PageHead {title} description={profile.text[0]?.text} listed={profile.finished} />

<section class="section band">
	<div class="col">
		<p class="eyebrow">
			<a href={localizeHref('/persecution/countries')}>{m.persecution_countries_title()}</a>
		</p>
		<h1>{title}</h1>
		<dl>
			<div>
				<dt>{m.persecution_place({ year: String(profile.year) })}</dt>
				<dd>{profile.rank}</dd>
			</div>
			<div>
				<dt>{m.persecution_col_score()}</dt>
				<dd>{m.persecution_score({ n: profile.score })}</dd>
			</div>
			{#if profile.government !== null}
				<div>
					<dt>{m.persecution_col_government()} ({profile.freedom_year})</dt>
					<dd>{GOVERNMENT[profile.government]()}</dd>
				</div>
			{/if}
		</dl>
		<SourceLine
			sources={profile.government === null
				? [profile.source]
				: [profile.source, profile.freedom_source]}
		/>
	</div>
</section>

<div class="body section col">
	<article>
		{#each profile.text as { text, sources }, i (i)}
			<p>{text}<Cite {sources} {references} /></p>
		{/each}
		{#if profile.causes.length}
			<h2>{m.persecution_behind_it()}</h2>
			<ul class="causes">
				{#each profile.causes as cause (cause)}<li>{cause}</li>{/each}
			</ul>
		{/if}
		{#if profile.parts}
			<h2>{m.persecution_parts()}</h2>
			<p class="muted note">{m.persecution_parts_note()}</p>
			<Parts countries={[{ name: profile.name, parts: profile.parts }]} />
			<SourceLine sources={[profile.parts_source]} />
		{/if}
		{#if profile.ranks.length > 1}
			<h2>{m.persecution_ranks()}</h2>
			<p class="muted note">{m.persecution_ranks_note()}</p>
			<Ranks ranks={profile.ranks} />
			<SourceLine sources={[profile.parts_source]} />
		{/if}
	</article>
	<aside>
		<section class="card" id="pray">
			<h2>{m.nav_pray()}</h2>
			<ul>
				{#each profile.pray as prayer (prayer)}<li>{prayer}</li>{/each}
			</ul>
		</section>
		<p>
			<a class="btn" href={localizeHref(`/persecution/compare?a=${profile.slug}`)}>
				{m.persecution_compare_with()}
			</a>
		</p>
		{#if profile.has_page}
			<p>
				<a class="btn" href={localizeHref(`/countries/${profile.slug}`)}>
					{m.about_country({ name: profile.name })}
				</a>
			</p>
		{/if}
	</aside>
</div>
{#if references.size}<div class="references col"><References {references} /></div>{/if}

{#if profile.subjects.length}
	<section class="section band">
		<div class="col">
			<div class="section-head"><h2>{m.persecution_more()}</h2></div>
			<PictureCards row guides={profile.subjects} under="/persecution" />
		</div>
	</section>
{/if}

<nav class="col turn" aria-label={m.persecution_countries_title()}>
	{#if profile.before}
		<a href={href(profile.before.slug)}>{profile.rank - 1}. {profile.before.name}</a>
	{/if}
	{#if profile.after}
		<a class="after" href={href(profile.after.slug)}>{profile.rank + 1}. {profile.after.name}</a>
	{/if}
</nav>

<style>
	dl {
		display: flex;
		flex-wrap: wrap;
		gap: 1.25rem 3rem;
		margin-block: 1.75rem 1.25rem;
	}
	dt {
		color: var(--muted);
		font-size: var(--fs-small);
	}
	dd {
		margin: 0;
		font: 600 1.6rem / 1.3 var(--font-display);
	}
	.body {
		display: grid;
		gap: 3rem clamp(2.5rem, 6vw, 5rem);
		padding-block-end: 2rem;
	}
	article > p {
		margin-block-end: 0.9rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	article h2 {
		margin-block: 2.5rem 0.75rem;
	}
	article .note {
		font-size: 1rem;
		line-height: 1.6;
	}
	.causes {
		display: grid;
		gap: 0.35rem;
		padding-inline-start: 1.2rem;
		list-style: disc;
	}
	aside {
		display: grid;
		align-content: start;
		gap: 0.75rem;
	}
	aside .card {
		padding: 1.25rem 1.4rem 1.4rem;
		background: var(--accent-soft);
		border-color: var(--accent-soft-border);
	}
	aside h2 {
		margin-block-end: 0.6rem;
		font-size: var(--fs-h3);
	}
	aside li + li {
		margin-block-start: 0.75rem;
		padding-block-start: 0.75rem;
		border-block-start: 1px solid var(--accent-soft-border);
	}
	.references {
		padding-block-end: 3.5rem;
	}
	.turn {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		padding-block: 2rem;
		font-weight: 600;
	}
	.turn a {
		padding-block: 0.6rem;
	}
	.after {
		margin-inline-start: auto;
	}
	@media (min-width: 900px) {
		.body {
			grid-template-columns: minmax(0, 1fr) 21rem;
		}
	}
</style>

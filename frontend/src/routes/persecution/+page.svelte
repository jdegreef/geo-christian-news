<script lang="ts">
	import JumpNav from '#lib/JumpNav.svelte';
	import LinkCards from '#lib/LinkCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import BigNumbers from '#lib/persecution/BigNumbers.svelte';
	import PressureMap from '#lib/persecution/PressureMap.svelte';
	import { dayName, localDay } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	/** How many countries to name beside the map. The rest are on their own page. */
	const TOP = 10;

	let { data } = $props();
	const hub = $derived(data.hub);
	const today = localDay(() => data.day);
	const prayer = $derived(hub.week[today.weekday]);
	const kind = (name: string) => hub.subjects.filter((s) => s.kind === name);
	const help = $derived(kind('help')[0]);
	const following = $derived(
		hub.timelines.map(({ key, title, summary }) => ({
			path: `/news/timelines/${key}`,
			title,
			summary
		}))
	);
	const deeper = $derived([
		...kind('deeper').map(({ key, title, summary }) => ({
			path: `/persecution/${key}`,
			title,
			summary
		})),
		{
			path: '/photo-essays/faith-kept-alive',
			title: m.persecution_essay(),
			summary: m.persecution_essay_intro()
		},
		{
			path: '/learn/understanding-persecution',
			title: m.persecution_course_title(),
			summary: m.persecution_course()
		}
	]);
	const tools = $derived([
		{
			path: '/persecution/day-of-prayer',
			title: m.persecution_day_title(),
			summary: m.persecution_day_intro()
		},
		{
			path: '/persecution/organisations',
			title: m.persecution_groups_title(),
			summary: m.persecution_groups_short()
		},
		{
			path: '/persecution/share',
			title: m.persecution_share(),
			summary: m.persecution_share_intro()
		},
		{
			path: '/persecution/report',
			title: m.persecution_report({ year: String(data.year) }),
			summary: m.persecution_report_intro()
		}
	]);
	const jumps = $derived([
		{ id: 'numbers', text: m.nav_numbers() },
		{ id: 'where', text: m.persecution_where_short() },
		{ id: 'forms', text: m.persecution_forms() },
		{ id: 'pray', text: m.nav_pray() },
		{ id: 'witnesses', text: m.persecution_witnesses_short() },
		{ id: 'help', text: m.persecution_help() }
	]);
</script>

<PageHead
	title={m.persecution_title()}
	description={m.persecution_intro()}
	listed={hub.finished}
	photo={hub.photo}
/>

{#snippet opening()}
	<p class="eyebrow">{m.persecution()}</p>
	<h1>{m.persecution_title()}</h1>
	<p class="lead">{m.persecution_lead()}</p>
	<div class="actions">
		<a class="btn light" href={localizeHref('/persecution/pray')}>{m.nav_pray()}</a>
		<a class="btn clear" href="#forms">{m.persecution_understand()}</a>
		<a class="btn clear" href="#help">{m.persecution_help()}</a>
	</div>
{/snippet}

{#if hub.photo}
	<PhotoHero photos={[hub.photo]} folder="{PHOTOS}/{hub.photo.folder}" children={opening} />
{:else}
	<section class="section band"><div class="col">{@render opening()}</div></section>
{/if}

<JumpNav items={jumps} />

<section class="minute section">
	<div class="col">
		<h2 class="eyebrow muted">{m.persecution_minute()}</h2>
		<p class="text">{hub.minute.text}</p>
		<SourceLine sources={hub.minute.sources} />
	</div>
</section>

<section id="numbers" class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.persecution_numbers()}</h2>
				<p class="muted">{m.persecution_numbers_note()}</p>
			</div>
		</div>
		<BigNumbers figures={hub.figures} />
	</div>
</section>

<section id="where" class="section">
	<div class="col">
		<div class="section-head">
			<h2>{m.persecution_where()}</h2>
			<a href={localizeHref('/persecution/countries')}>{m.persecution_where_link()}</a>
		</div>
		<PressureMap countries={data.places.countries} />
		<ol class="top">
			{#each data.places.countries.slice(0, TOP) as { slug, rank, name, score } (slug)}
				<li>
					<span class="muted">{rank}</span>
					<a href={localizeHref(`/persecution/countries/${slug}`)}>{name}</a>
					<b>{score}</b>
				</li>
			{/each}
		</ol>
		<SourceLine sources={[data.places.source]} />
	</div>
</section>

<section id="forms" class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.persecution_forms()}</h2>
				<p class="muted">{m.persecution_forms_note()}</p>
			</div>
		</div>
		<PictureCards row guides={kind('pressure')} under="/persecution" />
	</div>
</section>

<section id="pray" class="pray section">
	<div class="col">
		{#if hub.pray_photo}
			{const { folder, file, focus, alt } = $derived(hub.pray_photo)}
			<figure>
				<img
					src="{PHOTOS}/{folder}/{file}-800.webp"
					{alt}
					width="800"
					height="532"
					loading="lazy"
					style:object-position={focus}
				/>
				<figcaption><PhotoCredit photo={hub.pray_photo} /></figcaption>
			</figure>
		{/if}
		<div>
			<h2 class="eyebrow muted">{m.persecution_today({ day: dayName(today.weekday) })}</h2>
			<p class="title">{prayer.title}</p>
			<p class="text">{prayer.text}</p>
			<p class="small muted">{m.persecution_read({ verse: prayer.read })}</p>
			<a class="btn btn-solid" href={localizeHref('/persecution/pray')}>
				{m.persecution_week_link()}
			</a>
		</div>
	</div>
</section>

{#if hub.stories.length || following.length}
	<section id="now" class="section band">
		<div class="col">
			<div class="section-head">
				<h2>{m.persecution_now()}</h2>
				<a href={localizeHref('/topics/persecution#news')}>{m.news_all()}</a>
			</div>
			{#if hub.stories.length}<StoryList stories={hub.stories} places />{/if}
			{#if following.length}<div class="following"><LinkCards cards={following} /></div>{/if}
		</div>
	</section>
{/if}

<section id="witnesses" class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.persecution_witnesses()}</h2>
				<p class="muted">{m.persecution_history_intro()}</p>
			</div>
			<a href={localizeHref('/persecution/history')}>{m.persecution_history_link()}</a>
		</div>
		<PictureCards row guides={hub.witnesses} under="/articles" />
	</div>
</section>

<section id="help" class="section band">
	<div class="col">
		{#if help}
			<div class="help">
				<h2>{help.title}</h2>
				<p>{help.summary}</p>
				<a class="btn btn-solid" href={localizeHref(`/persecution/${help.key}`)}>
					{m.persecution_help_link()}
				</a>
			</div>
		{/if}
		<h2 class="deeper">{m.persecution_tools()}</h2>
		<LinkCards cards={tools} />
		<h2 class="deeper">{m.persecution_deeper()}</h2>
		<LinkCards cards={deeper} />
		<p class="safe small muted">{m.persecution_safe()}</p>
	</div>
</section>

<style>
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 1.5rem;
	}
	.light {
		background: #f8f1e4;
		border-color: #f8f1e4;
		color: #221c15;
	}
	.light:hover {
		background: #ffffff;
	}
	.clear {
		background: rgb(18 14 9 / 0.45);
		border-color: rgb(248 241 228 / 0.7);
		color: #f8f1e4;
	}
	.clear:hover {
		background: rgb(18 14 9 / 0.75);
	}
	.minute .text {
		max-width: 50rem;
		margin-block: 1rem 1.5rem;
		font: 400 clamp(1.25rem, 2.6vw, 1.6rem) / 1.5 var(--font-display);
	}
	.top {
		columns: 16rem 3;
		column-gap: 3rem;
		margin-block: 0.5rem 1.5rem;
	}
	.top li {
		display: grid;
		grid-template-columns: 1.75rem 1fr auto;
		align-items: baseline;
		padding-block: 0.5rem;
		border-block-end: 1px solid var(--border);
		break-inside: avoid;
	}
	.pray .col {
		display: grid;
		gap: 2rem clamp(2rem, 5vw, 4.5rem);
		align-items: center;
	}
	.pray img {
		display: block;
		width: 100%;
		height: auto;
		border-radius: var(--radius-card);
	}
	figcaption {
		margin-block-start: 0.5rem;
		color: var(--muted);
		font-size: var(--fs-eyebrow);
	}
	.pray .title {
		margin-block: 0.5rem 0.75rem;
		font: 600 var(--fs-display) / 1.15 var(--font-display);
	}
	.pray .text {
		font-size: 1.125rem;
	}
	.pray .small {
		margin-block: 0.75rem 1.5rem;
	}
	.following {
		margin-block-start: 1.5rem;
	}
	.help p {
		margin-block: 0.6rem 1.25rem;
		font-size: 1.125rem;
	}
	.deeper {
		margin-block: 3rem 1.25rem;
	}
	.safe {
		margin-block-start: 2rem;
	}
	@media (min-width: 800px) {
		.pray .col {
			grid-template-columns: 1fr 1fr;
		}
	}
</style>

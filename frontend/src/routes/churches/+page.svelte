<script lang="ts">
	import FindPills from '#lib/FindPills.svelte';
	import LinkCards from '#lib/LinkCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import SlidePreview from '#lib/SlidePreview.svelte';
	import { isoOf, localDay, shortDate, sundayFrom } from '#lib/dates.svelte.ts';
	import { hasSection } from '#lib/languages.ts';
	import { momentOn } from '#lib/moment.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { momentSlide } from '#lib/slides/pack.ts';

	let { data } = $props();
	const today = localDay(() => data.day);
	const sunday = $derived(sundayFrom(today.current));
	const found = $derived(momentOn(data.moments, sunday));
	const slide = $derived(
		found && momentSlide(found.country.slug, found.country.name, found.moment)
	);
	const packs = $derived(
		data.countries.map(({ slug, name }) => ({
			key: slug,
			text: name,
			href: localizeHref(`/countries/${slug}/pack`),
			on: false
		}))
	);
	const more = [
		{ path: '/church-map', title: m.churchmap_title, summary: m.churchmap_intro },
		{ path: '/facts', title: m.facts_title, summary: m.facts_page_intro },
		{ path: '/infographics', title: m.info_title, summary: m.info_intro },
		{ path: '/pray/calendar', title: m.pray_calendar, summary: m.pray_calendar_intro },
		{ path: '/learn', title: m.learn_title, summary: m.learn_intro }
	]
		.filter(({ path }) => hasSection(path, getLocale()))
		.map(({ path, title, summary }) => ({ path, title: title(), summary: summary() }));
</script>

<!-- Out of search engines until the owner has seen it. -->
<PageHead
	title={m.churches_title()}
	description={m.churches_intro()}
	listed={false}
	photo={data.photo}
/>

{#snippet words()}
	<h1>{m.churches_title()}</h1>
	<p class="lead">{m.churches_intro()}</p>
{/snippet}
{#if data.photo}
	<PhotoHero photos={[data.photo]} folder="{PHOTOS}/home" children={words} part />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

{#if slide}
	<section class="section">
		<div class="col sunday">
			<div>
				<p class="eyebrow">{m.moment_for({ date: shortDate(isoOf(sunday)) })}</p>
				<h2>{m.churches_sunday()}</h2>
				<p>{m.moment_intro()}</p>
				<a class="btn btn-primary" href={localizeHref('/mission-moment')}>
					{m.churches_sunday_get()}
				</a>
			</div>
			<SlidePreview {slide} />
		</div>
	</section>
{/if}

{#if packs.length}
	<section class="section band">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.churches_packs()}</h2>
					<p class="muted">{m.churches_packs_intro()}</p>
				</div>
			</div>
			<FindPills label={m.churches_packs()} items={packs} folded />
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head"><h2>{m.churches_more()}</h2></div>
		<LinkCards cards={more} />
	</div>
</section>

<style>
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.sunday {
		display: grid;
		gap: 2rem 4rem;
		align-items: center;
	}
	.sunday h2 {
		margin-block: 0.4rem 0.5rem;
	}
	.sunday .btn {
		margin-block-start: 1.25rem;
	}
	@media (min-width: 900px) {
		.sunday {
			grid-template-columns: minmax(0, 1fr) minmax(0, 1.5fr);
		}
	}
</style>

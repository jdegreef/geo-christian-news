<script lang="ts">
	import { page } from '$app/state';
	import CopyButton from '#lib/CopyButton.svelte';
	import DownloadButton from '#lib/DownloadButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import SlidePreview from '#lib/SlidePreview.svelte';
	import { dayOf, isoOf, localDay, shortDate, sundayFrom } from '#lib/dates.svelte.ts';
	import { momentOn } from '#lib/moment.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { slideAsPicture } from '#lib/slides/canvas.ts';
	import { momentSlide, momentWords } from '#lib/slides/pack.ts';
	import { slidesAsPowerPoint } from '#lib/slides/powerpoint.ts';

	let { data } = $props();
	const today = localDay(() => data.day);
	const thisSunday = $derived(sundayFrom(today.current));
	const asked = $derived(dayOf(page.url.searchParams.get('sunday')));
	const sunday = $derived(asked === undefined ? thisSunday : sundayFrom(asked));
	const found = $derived(momentOn(data.countries, sunday));
	const slide = $derived(
		found && momentSlide(found.country.slug, found.country.name, found.moment)
	);
	const words = $derived(found && momentWords(found.country.name, found.moment));
	const file = $derived(`mission-moment-${isoOf(sunday)}`);
	const coming = $derived(
		[0, 1, 2, 3, 4, 5, 6, 7].flatMap((ahead) => {
			const day = thisSunday + ahead * 7;
			const next = momentOn(data.countries, day);
			return next ? { ...next, day } : [];
		})
	);
</script>

<PageHead title={m.moment_title()} description={m.moment_intro()} listed={false} />

<section class="section band">
	<div class="col">
		<p class="eyebrow"><a href={localizeHref('/churches')}>{m.churches_title()}</a></p>
		<h1>{m.moment_title()}</h1>
		<p class="intro">{m.moment_intro()}</p>
		{#if found && slide && words}
			<div class="week">
				<div>
					<p class="eyebrow">{m.moment_for({ date: shortDate(isoOf(sunday)) })}</p>
					<SlidePreview {slide} />
					<div class="actions">
						<DownloadButton
							label={m.download_slides()}
							file="{file}.pptx"
							make={() => slidesAsPowerPoint(slide.title, [slide])}
							solid
						/>
						<DownloadButton
							label={m.download_picture()}
							file="{file}.jpg"
							make={() => slideAsPicture(slide)}
						/>
					</div>
				</div>
				<div class="card say">
					<h2>{m.moment_say()}</h2>
					<p class="small muted">{m.moment_say_about()}</p>
					<p class="words">{words}</p>
					<div class="actions"><CopyButton text={words} label={m.moment_copy()} /></div>
					<a class="source" href={found.moment.fact.source.url}>
						{m.source()}
						{found.moment.fact.source.publisher}, {found.moment.fact.source.title}
					</a>
					<p>
						<a href={localizeHref(`/countries/${found.country.slug}/pack`)}>
							{m.pack_teaser({ name: found.country.name })}
						</a>
					</p>
				</div>
			</div>
		{/if}
	</div>
</section>

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.moment_next()}</h2>
				<p class="muted">{m.moment_next_about()}</p>
			</div>
		</div>
		<ol class="coming">
			{#each coming as { day, country, moment } (day)}
				<li>
					<a
						class="card"
						href={localizeHref(`/mission-moment?sunday=${isoOf(day)}`)}
						aria-current={day === sunday ? 'date' : undefined}
					>
						<span class="eyebrow">{shortDate(isoOf(day))}</span>
						<b>{country.name}</b>
						<span class="small">{moment.prayer.title}</span>
					</a>
				</li>
			{/each}
		</ol>
	</div>
</section>

<style>
	.intro {
		margin-block: 0.75rem 2rem;
		font-size: 1.125rem;
	}
	.eyebrow {
		color: var(--muted);
	}
	.week {
		display: grid;
		gap: 1.5rem;
	}
	.week .eyebrow {
		margin-block-end: 0.6rem;
	}
	@media (min-width: 960px) {
		.week {
			grid-template-columns: 1.7fr 1fr;
		}
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		margin-block-start: 1rem;
	}
	.say {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
		padding: 1.5rem;
	}
	.say .actions {
		margin: 0;
	}
	.words {
		font-size: 1.125rem;
		white-space: pre-line;
	}
	.coming {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(15rem, 100%), 1fr));
		gap: 1rem;
	}
	.coming a {
		display: grid;
		gap: 0.2rem;
		height: 100%;
		padding: 1.1rem 1.25rem;
		color: var(--text);
	}
	.coming a:hover {
		border-color: var(--bar-strong);
		text-decoration: none;
	}
	.coming a[aria-current] {
		background: var(--accent-soft);
		border-color: var(--bar-strong);
	}
	.coming b {
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
</style>

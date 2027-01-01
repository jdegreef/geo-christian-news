<script lang="ts">
	import DownloadButton from '#lib/DownloadButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import SlidePreview from '#lib/SlidePreview.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { daySlides } from '#lib/slides/persecution.ts';
	import { slidesAsPowerPoint } from '#lib/slides/powerpoint.ts';

	let { data } = $props();
	const day = $derived(data.day);
	/** The slides are drawn when a reader first opens them. */
	let opened = $state(false);
</script>

<PageHead
	title={m.persecution_day_heading()}
	description={m.persecution_day_intro()}
	listed={day.finished}
	photo={day.photo}
/>

{#snippet opening()}
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{m.persecution_day_heading()}</h1>
	<p class="lead">{m.persecution_day_intro()}</p>
{/snippet}

{#if day.photo}
	<PhotoHero photos={[day.photo]} folder="{PHOTOS}/{day.photo.folder}" children={opening} />
{:else}
	<section class="section band"><div class="col">{@render opening()}</div></section>
{/if}

<section class="section">
	<div class="col">
		<p class="about">{day.about.text}</p>
		<SourceLine sources={day.about.sources} />
		<div class="actions">
			<DownloadButton
				label={m.persecution_day_slides()}
				file="day-of-prayer.pptx"
				make={() => slidesAsPowerPoint(m.persecution_day_heading(), daySlides(day))}
				solid
			/>
			<a class="btn" href={localizeHref('/persecution/day-of-prayer/handout')}>
				{m.persecution_day_handout()}
			</a>
			<a class="btn" href={localizeHref('/persecution/pray/print')}>{m.persecution_print()}</a>
		</div>
		<details
			ontoggle={(event) => {
				if (event.currentTarget.open) opened = true;
			}}
		>
			<summary>{m.learn_kit_preview()}</summary>
			{#if opened}
				<ol class="slides">
					{#each daySlides(day) as slide (slide.title)}
						<li><SlidePreview {slide} width={800} /></li>
					{/each}
				</ol>
			{/if}
		</details>
	</div>
</section>

<section class="section band">
	<div class="col">
		<h2>{m.persecution_day_order()}</h2>
		<ol class="steps">
			{#each day.steps as { minutes, title, text } (title)}
				<li>
					<b>{m.learn_kit_minutes({ n: String(minutes) })}</b>
					<div>
						<h3>{title}</h3>
						<p>{text}</p>
					</div>
				</li>
			{/each}
		</ol>
		<h2>{m.persecution_day_care()}</h2>
		<ul class="care">
			{#each day.care as line (line)}<li>{line}</li>{/each}
		</ul>
	</div>
</section>

<section class="section" id="children">
	<div class="col">
		<p class="eyebrow muted">{m.persecution_day_children()}</p>
		<h2>{day.children.title}</h2>
		<p class="story">{day.children.text}</p>
		<SourceLine sources={day.children.sources} />
		<div class="three">
			<section class="card">
				<h3>{m.persecution_day_ask()}</h3>
				<ul class="care">
					{#each day.children.ask as question (question)}<li>{question}</li>{/each}
				</ul>
			</section>
			<section class="card">
				<h3>{m.persecution_day_make()}</h3>
				<p>{day.children.make}</p>
			</section>
			<section class="card">
				<h3>{m.nav_pray()}</h3>
				<p>{day.children.pray}</p>
			</section>
		</div>
	</div>
</section>

<style>
	.eyebrow a {
		color: inherit;
	}
	.about {
		margin-block-end: 0.75rem;
		font-size: 1.125rem;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block: 1.75rem 1rem;
	}
	summary {
		min-height: 44px;
		padding-block: 0.6rem;
		color: var(--accent);
		font-weight: 600;
		cursor: pointer;
	}
	.slides {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(18rem, 100%), 1fr));
		gap: 1rem;
	}
	.steps {
		max-width: 52rem;
		margin-block: 1rem 3rem;
	}
	.steps li {
		display: grid;
		grid-template-columns: 6.5rem minmax(0, 1fr);
		gap: 1rem;
		align-items: baseline;
		padding-block: 1.1rem;
		border-block-end: 1px solid var(--border);
	}
	.steps b {
		color: var(--hue-ochre);
		font: 600 1.05rem / 1.3 var(--font-display);
	}
	.steps h3 {
		margin-block-end: 0.25rem;
	}
	.care {
		display: grid;
		gap: 0.5rem;
		margin-block-start: 0.75rem;
		padding-inline-start: 1.2rem;
		list-style: disc;
	}
	.story {
		margin-block: 0.75rem;
		font: 400 1.25rem / 1.6 var(--font-display);
	}
	.three {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 1rem;
		margin-block-start: 1.75rem;
	}
	.three .card {
		padding: 1.25rem 1.4rem;
	}
	.three h3 {
		margin-block-end: 0.5rem;
	}
</style>

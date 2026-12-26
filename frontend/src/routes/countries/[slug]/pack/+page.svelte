<script lang="ts">
	import DownloadButton from '#lib/DownloadButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import SlidePreview from '#lib/SlidePreview.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { packSlides } from '#lib/slides/pack.ts';
	import { slidesAsPowerPoint } from '#lib/slides/powerpoint.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const home = $derived(`/countries/${country.slug}`);
	const slides = $derived(packSlides(country));
</script>

<!-- Never in search engines: it repeats the country page. -->
<PageHead title={m.pack_title({ name: country.name })} listed={false} />

<section class="section band">
	<div class="col">
		<p class="eyebrow">
			<a href={localizeHref(home)}>{m.about_country({ name: country.name })}</a>
		</p>
		<h1>{m.pack_title({ name: country.name })}</h1>
		<p class="intro">{m.pack_intro({ name: country.name })}</p>
		<ul class="parts">
			<li class="card">
				<h2>{m.pack_slides()}</h2>
				<p>{m.pack_slides_about({ n: slides.length })}</p>
				<div>
					<DownloadButton
						label={m.download_slides()}
						file="{country.slug}-country-pack.pptx"
						make={() => slidesAsPowerPoint(m.pack_church_in({ name: country.name }), slides)}
						solid
					/>
				</div>
			</li>
			<li class="card">
				<h2>{m.pack_handout()}</h2>
				<p>{m.pack_handout_about()}</p>
				<div>
					<a
						class="btn btn-primary"
						href={localizeHref(`${home}/handout`)}
						aria-label="{m.pack_open()}: {m.pack_handout()}"
					>
						{m.pack_open()}
					</a>
				</div>
			</li>
			{#if country.prayers.length}
				<li class="card">
					<h2>{m.pack_sheet()}</h2>
					<p>{m.pack_sheet_about()}</p>
					<div>
						<a
							class="btn btn-primary"
							href={localizeHref(`${home}/prayer-sheet`)}
							aria-label="{m.pack_open()}: {m.pack_sheet()}"
						>
							{m.pack_open()}
						</a>
					</div>
				</li>
			{/if}
		</ul>
	</div>
</section>

<section class="section">
	<div class="col">
		<div class="section-head"><h2>{m.pack_preview()}</h2></div>
		<ol class="slides">
			{#each slides as slide, i (i)}
				<li><SlidePreview {slide} width={900} /></li>
			{/each}
		</ol>
	</div>
</section>

<style>
	.eyebrow {
		margin-block-end: 0.6rem;
	}
	.intro {
		margin-block: 1rem 2rem;
		font-size: 1.125rem;
	}
	.parts {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 1.25rem;
	}
	.parts li {
		display: flex;
		flex-direction: column;
		gap: 0.6rem;
		padding: 1.5rem;
	}
	.parts div {
		margin-block-start: auto;
		padding-block-start: 0.6rem;
	}
	.slides {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(20rem, 100%), 1fr));
		gap: 1.25rem;
	}
</style>

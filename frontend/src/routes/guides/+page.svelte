<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const start = $derived(data.guides.find((g) => g.kind === 'start'));
	const flagships = $derived(data.guides.filter((g) => g.kind === 'flagship'));
	const comparisons = $derived(data.guides.filter((g) => g.kind === 'compare'));
	const traditions = $derived(data.guides.filter((g) => g.kind === 'tradition'));
	const practical = $derived(data.guides.filter((g) => g.kind === 'practical'));
	const stories = $derived(data.guides.filter((g) => g.kind === 'stories'));
	const questions = $derived(data.guides.filter((g) => g.kind === 'question'));
</script>

<PageHead
	title={m.guides_title()}
	description={m.guides_intro()}
	listed={data.guides.some((g) => g.finished)}
/>

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.guides_title()}</h1>
				<p class="muted">{m.guides_intro()}</p>
			</div>
		</div>

		{#if start}
			<article class={['card', start.photo && 'pictured']}>
				<div>
					<p class="eyebrow">{m.guides_start()}</p>
					<h2>{start.title}</h2>
					<p>{start.summary}</p>
					<a class="btn btn-primary" href={localizeHref(`/guides/${start.key}`)}>
						{m.guides_read()}
					</a>
				</div>
				{#if start.photo}
					{const photo = $derived(start.photo)}
					<figure>
						<img
							src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
							width={photo.width}
							height={photo.height}
							alt={photo.alt}
							style:object-position={photo.focus}
						/>
						<figcaption class="muted">{photo.caption}. <PhotoCredit {photo} /></figcaption>
					</figure>
				{/if}
			</article>
		{/if}
	</div>
</section>

{#if flagships.length}
	<section class="section band" id="in-depth">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_flagship()}</h2>
					<p class="muted">{m.guides_flagship_intro()}</p>
				</div>
			</div>
			<PictureCards guides={flagships} />
		</div>
	</section>
{/if}

{#if questions.length}
	<section class="section" id="questions">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_questions()}</h2>
					<p class="muted">{m.guides_questions_intro()}</p>
				</div>
			</div>
			<PictureCards guides={questions} />
		</div>
	</section>
{/if}

{#if practical.length}
	<section class="section band" id="practical">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_practical()}</h2>
					<p class="muted">{m.guides_practical_intro()}</p>
				</div>
			</div>
			<PictureCards guides={practical} />
		</div>
	</section>
{/if}

{#if traditions.length}
	<section class="section" id="traditions">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_traditions()}</h2>
					<p class="muted">{m.guides_traditions_intro()}</p>
				</div>
				<a href={localizeHref('/family-tree')}>{m.tree_link()}</a>
			</div>
			<PictureCards guides={traditions} />
		</div>
	</section>
{/if}

{#if comparisons.length}
	<section class="section band" id="side-by-side">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_compare()}</h2>
					<p class="muted">{m.guides_compare_intro()}</p>
				</div>
			</div>
			<PictureCards guides={comparisons} />
		</div>
	</section>
{/if}

{#if stories.length}
	<section class="section" id="stories">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_stories()}</h2>
					<p class="muted">{m.guides_stories_intro()}</p>
				</div>
			</div>
			<PictureCards guides={stories} />
		</div>
	</section>
{/if}

<style>
	article {
		display: grid;
		overflow: hidden;
	}
	article > div {
		align-self: center;
		padding: clamp(1.5rem, 4vw, 3rem);
	}
	.eyebrow {
		color: var(--muted);
	}
	article h2 {
		margin-block: 0.5rem 0.75rem;
	}
	.btn {
		margin-block-start: 1.25rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 10;
		object-fit: cover;
		background: var(--surface-2);
	}
	figcaption {
		padding: 0.5rem 1rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
	@media (min-width: 800px) {
		.pictured {
			grid-template-columns: 1fr 1fr;
		}
	}
</style>

<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const path = $derived(data.path);
</script>

{#snippet words()}
	<p class="eyebrow"><a href={localizeHref('/learn')}>{m.learn_title()}</a></p>
	<h1>{path.title}</h1>
	<p class="lead">{path.summary}</p>
{/snippet}

<PageHead title={path.title} description={path.summary} listed={false} />
{#key path.key}
	{#if path.photo}
		<PhotoHero photos={[path.photo]} folder="{PHOTOS}/{path.photo.folder}" children={words} />
	{:else}
		<section class="section band"><div class="col">{@render words()}</div></section>
	{/if}
{/key}

<div class="section col">
	<div class="intro">
		{#each path.intro as line (line)}<p>{line}</p>{/each}
	</div>
	<ol class="stages">
		{#each path.stages as { title, steps }, i (title)}
			<li>
				<span class="number" aria-hidden="true">{i + 1}</span>
				<div>
					<h2>{title}</h2>
					<ul>
						{#each steps as step (step.path)}
							<li>
								<a class="card" href={localizeHref(step.path)}>
									<h3>{step.title}</h3>
									<p class="small">{step.why}</p>
								</a>
							</li>
						{/each}
					</ul>
				</div>
			</li>
		{/each}
	</ol>
</div>

{#if data.others.length}
	<section class="section band">
		<div class="col">
			<div class="section-head">
				<h2>{m.learn_paths_other()}</h2>
				<a href={localizeHref('/learn')}>{m.learn_all()}</a>
			</div>
			<PictureCards guides={data.others} under="/learn/paths" />
		</div>
	</section>
{/if}

<style>
	.eyebrow a {
		color: inherit;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.intro {
		display: grid;
		gap: 0.75rem;
		font-size: 1.125rem;
		line-height: 1.7;
	}
	.stages > li {
		position: relative;
		display: grid;
		grid-template-columns: 2.75rem minmax(0, 1fr);
		gap: 1.25rem;
		margin-block-start: 3rem;
	}
	/* The line that runs from one stage to the next. */
	.stages > li:not(:last-child)::before {
		content: '';
		position: absolute;
		inset-block: 3.25rem -2.5rem;
		inset-inline-start: 1.375rem;
		border-inline-start: 1px solid var(--border-strong);
	}
	.number {
		display: grid;
		place-items: center;
		width: 2.75rem;
		height: 2.75rem;
		border: 1px solid var(--gold);
		border-radius: var(--radius-pill);
		font: 600 1.125rem / 1 var(--font-display);
	}
	h2 {
		margin-block: 0.3rem 1rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(17rem, 100%), 1fr));
		gap: 1rem;
	}
	a.card {
		display: block;
		height: 100%;
		padding: 1.15rem 1.25rem 1.25rem;
		color: var(--text);
	}
	a.card:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
		text-decoration: none;
	}
	h3 {
		margin-block-end: 0.35rem;
	}
	@media (max-width: 599.98px) {
		.stages > li {
			grid-template-columns: minmax(0, 1fr);
			gap: 0.5rem;
		}
		.stages > li::before {
			display: none;
		}
	}
</style>

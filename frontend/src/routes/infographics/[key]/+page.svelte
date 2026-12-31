<script lang="ts">
	import type { Component } from 'svelte';
	import Cite from '#lib/Cite.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import References from '#lib/References.svelte';
	import BibleTranslation from '#lib/drawings/BibleTranslation.svelte';
	import OrthodoxChurch from '#lib/drawings/OrthodoxChurch.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';

	/** Each explainer's drawing, and where on it the numbers go, in hundredths of its size. */
	const DRAWINGS: Record<string, { drawing: Component; numbers: [number, number][] }> = {
		'orthodox-church': {
			drawing: OrthodoxChurch,
			numbers: [
				[15.5, 61.5],
				[41.5, 66],
				[57, 19],
				[33.5, 62.5],
				[73.6, 61.5],
				[84, 89.5],
				[77, 89.5],
				[90.5, 62]
			]
		},
		'bible-translation': {
			drawing: BibleTranslation,
			numbers: [
				[5.5, 15],
				[30.2, 15],
				[54.8, 15],
				[79.5, 15],
				[79.5, 59.5],
				[54.8, 59.5],
				[30.2, 59.5],
				[5.5, 59.5]
			]
		}
	};

	let { data } = $props();
	const explainer = $derived(data.explainer);
	const { drawing: Drawing, numbers } = $derived(DRAWINGS[explainer.key]);
	const references = $derived(
		numbered(explainer.steps.flatMap((step) => step.passages.flatMap((p) => p.sources)))
	);
</script>

<PageHead title={explainer.title} description={explainer.summary} listed={explainer.finished} />

<div class="section col">
	<header>
		<p class="eyebrow no-print">
			<a href={localizeHref('/infographics')}>{m.info_title()}</a>
		</p>
		<h1>{explainer.title}</h1>
		<p class="intro">{explainer.summary}</p>
	</header>

	<figure>
		<div class="drawing paper" role="img" aria-label={explainer.drawing}><Drawing /></div>
		<ol class="numbers">
			{#each explainer.steps as step, i (step.title)}
				<li style:left="{numbers[i][0]}%" style:top="{numbers[i][1]}%">
					<a href="#step-{i + 1}" aria-label="{i + 1}. {step.title}">{i + 1}</a>
				</li>
			{/each}
		</ol>
	</figure>
	<p class="small muted note">{explainer.note}</p>
	<button class="btn no-print" onclick={() => window.print()}>{m.print()}</button>

	<ol class="steps">
		{#each explainer.steps as step, i (step.title)}
			<li id="step-{i + 1}">
				<h2><span aria-hidden="true">{i + 1}</span>{step.title}</h2>
				{#each step.passages as passage (passage.text)}
					<p>{passage.text}<Cite sources={passage.sources} {references} /></p>
				{/each}
			</li>
		{/each}
	</ol>
	<p class="no-print">
		<a class="btn btn-primary" href={localizeHref(`/guides/${explainer.guide}`)}>
			{m.info_guide()}
		</a>
	</p>
	<div class="references"><References {references} /></div>
</div>

{#if data.others.length}
	<section class="section band no-print">
		<div class="col">
			<div class="section-head"><h2>{m.info_explainers()}</h2></div>
			<PictureCards guides={data.others} under="/infographics" />
		</div>
	</section>
{/if}

<style>
	.eyebrow {
		margin-block-end: 0.6rem;
	}
	.intro {
		margin-block: 1rem 2rem;
		font-size: 1.125rem;
	}
	figure {
		position: relative;
	}
	.drawing {
		overflow: hidden;
		border: 1px solid var(--border);
		border-radius: var(--radius-card);
	}
	.drawing :global(svg) {
		display: block;
		width: 100%;
		height: auto;
	}
	/* The places are on the picture, so they stay put where a language runs right to left. */
	.numbers li {
		position: absolute;
		transform: translate(-50%, -50%);
	}
	.numbers a,
	h2 span {
		display: grid;
		place-items: center;
		width: 2.1rem;
		height: 2.1rem;
		border: 2px solid var(--accent-contrast);
		border-radius: var(--radius-pill);
		background: var(--accent);
		color: var(--accent-contrast);
		font: 600 var(--fs-body) / 1 var(--font-sans);
	}
	.numbers a:hover {
		text-decoration: none;
		transform: scale(1.12);
	}
	.note {
		margin-block: 0.75rem 1.25rem;
	}
	.steps {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(24rem, 100%), 1fr));
		gap: 2.25rem 3rem;
		margin-block: 3rem 2.5rem;
	}
	.steps li:target h2 span {
		outline: 3px solid var(--gold);
	}
	h2 {
		display: flex;
		align-items: center;
		gap: 0.7rem;
	}
	h2 span {
		flex: none;
	}
	.steps p {
		margin-block-start: 0.6rem;
	}
	.references {
		margin-block-start: 3.5rem;
	}
	/* Smaller numbers on a phone, but still 24 pixels to tap. */
	@media (max-width: 639.98px) {
		.numbers a {
			width: 1.6rem;
			height: 1.6rem;
			border-width: 1.5px;
			font-size: var(--fs-small);
		}
	}
	@media print {
		.section {
			padding-block: 0;
		}
		.steps {
			grid-template-columns: 1fr 1fr;
			gap: 0.9rem 1.5rem;
			margin-block: 1rem;
			font-size: 10pt;
			line-height: 1.45;
		}
		.steps h2 {
			font-size: 1.05rem;
		}
		.drawing,
		.numbers a,
		h2 span {
			print-color-adjust: exact;
		}
		.references {
			margin-block-start: 1rem;
		}
	}
</style>

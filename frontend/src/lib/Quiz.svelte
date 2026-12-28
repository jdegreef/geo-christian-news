<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { Question } from '#lib/types.ts';

	/** Questions to answer one at a time. Nothing a reader does here is stored or sent. */
	let { questions }: { questions: Question[] } = $props();

	let chosen = $state<Record<number, number>>({});
	const done = $derived(Object.keys(chosen).length === questions.length);
	const score = $derived(questions.filter(({ answer }, i) => chosen[i] === answer).length);
	let list: HTMLOListElement;

	function again() {
		chosen = {};
		list.querySelector('button')?.focus();
	}
</script>

<ol bind:this={list}>
	{#each questions as { question, answers, answer: right, reply, photo, source }, i (i)}
		{const answered = $derived(i in chosen)}
		<li class="card">
			{#if photo}
				<img
					src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
					width={photo.width}
					height={photo.height}
					alt={photo.alt}
					style:object-position={photo.focus}
					loading="lazy"
				/>
				<!-- The caption names the place, so it waits for an answer. -->
				<p class="credit muted">{answered ? `${photo.caption}. ` : ''}<PhotoCredit {photo} /></p>
			{/if}
			{#if questions.length > 1}
				<p class="eyebrow muted">{m.children_question({ n: String(i + 1) })}</p>
			{/if}
			<h3 id="question-{i}">{question}</h3>
			<div class="answers" role="group" aria-labelledby="question-{i}">
				{#each answers as answer, a (answer)}
					<button
						class={{ right: answered && a === right, wrong: chosen[i] === a && a !== right }}
						aria-pressed={chosen[i] === a}
						aria-disabled={answered}
						onclick={() => {
							if (!answered) chosen[i] = a;
						}}
					>
						{answer}
					</button>
				{/each}
			</div>
			<div class="reply" role="status">
				{#if answered}
					<p>
						<b>
							{chosen[i] === right
								? m.children_right()
								: m.children_wrong({ answer: answers[right] })}
						</b>
						{reply}
					</p>
					{#if source}
						<p>
							<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
						</p>
					{/if}
				{/if}
			</div>
		</li>
	{/each}
</ol>
{#if questions.length > 1}
	<div class="score" role="status">
		{#if done}
			<p>{m.children_score({ n: String(score), total: String(questions.length) })}</p>
			<button class="btn" onclick={again}>{m.children_again()}</button>
		{/if}
	</div>
{/if}

<style>
	ol {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(21rem, 100%), 1fr));
		gap: 1.25rem;
	}
	li {
		display: flex;
		flex-direction: column;
		padding: 1.25rem;
		break-inside: avoid;
	}
	img {
		display: block;
		width: calc(100% + 2.5rem);
		max-width: none;
		height: auto;
		margin: -1.25rem -1.25rem 0;
		aspect-ratio: 3 / 2;
		object-fit: cover;
		border-radius: var(--radius-card) var(--radius-card) 0 0;
		background: var(--surface-2);
	}
	.credit {
		margin-block: 0.5rem 1rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
	.answers {
		display: grid;
		gap: 0.6rem;
		margin-block: 1rem 0.75rem;
	}
	.answers button {
		min-height: 48px;
		padding: 0.6rem 1rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font: 500 1.0625rem / 1.4 var(--font-sans);
		text-align: start;
		cursor: pointer;
	}
	.answers button:not([aria-disabled='true']):hover {
		background: var(--accent-soft);
	}
	.answers button[aria-disabled='true'] {
		cursor: default;
	}
	.right::before {
		content: '✓ ' / '';
	}
	.wrong::before {
		content: '✗ ' / '';
	}
	.answers .right {
		border-color: var(--hue-cypress);
		background: var(--hue-cypress-soft);
		font-weight: 700;
	}
	.answers .wrong {
		border-style: dashed;
		color: var(--muted);
	}
	.reply {
		min-height: 1.65em;
	}
	.score {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem 1.5rem;
		min-height: 48px;
		margin-block-start: 1.5rem;
		font: 600 var(--fs-h2) / 1.3 var(--font-display);
	}
	@media print {
		.score,
		.reply {
			display: none;
		}
	}
</style>

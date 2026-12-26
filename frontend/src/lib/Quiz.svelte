<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { ChildrensFact } from '#lib/types.ts';

	/** One question for each fact. Nothing a child does here is stored or sent. */
	let { facts }: { facts: ChildrensFact[] } = $props();

	let chosen = $state<Record<number, number>>({});
	const done = $derived(Object.keys(chosen).length === facts.length);
	const score = $derived(facts.filter((fact, i) => chosen[i] === fact.answer).length);
	let list: HTMLOListElement;

	function again() {
		chosen = {};
		list.querySelector('button')?.focus();
	}
</script>

<ol bind:this={list}>
	{#each facts as fact, i (fact.question)}
		{const answered = $derived(i in chosen)}
		<li class="card">
			<p class="eyebrow muted">{m.children_question({ n: String(i + 1) })}</p>
			<h3 id="question-{i}">{fact.question}</h3>
			<div class="answers" role="group" aria-labelledby="question-{i}">
				{#each fact.answers as answer, a (answer)}
					<button
						class={{
							right: answered && a === fact.answer,
							wrong: chosen[i] === a && a !== fact.answer
						}}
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
			<p class="reply" role="status">
				{#if answered}
					{chosen[i] === fact.answer
						? m.children_right()
						: m.children_wrong({ answer: fact.answers[fact.answer] })}
				{/if}
			</p>
		</li>
	{/each}
</ol>
<div class="score" role="status">
	{#if done}
		<p>{m.children_score({ n: String(score), total: String(facts.length) })}</p>
		<button class="btn" onclick={again}>{m.children_again()}</button>
	{/if}
</div>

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
		margin-block-start: auto;
		font-weight: 600;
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

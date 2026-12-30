<script lang="ts">
	import LessonMap from '#lib/LessonMap.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { STEP } from '#lib/learn.ts';
	import { m } from '#lib/paraglide/messages.js';

	/** One sheet for each person in the group: the main things, and room to write. */
	let { data } = $props();
	const course = $derived(data.course);
	const lesson = $derived(data.lesson);
	const step = $derived(STEP[course.kind]({ n: String(lesson.number) }));
</script>

<PageHead title="{lesson.title}: {m.learn_handout()}" listed={false} />
<Sheet
	back="/learn/{course.key}/kit#part-{lesson.number}"
	label={m.learn_kit_title({ title: course.title })}
	more="/learn/{course.key}/{lesson.number}"
>
	<p class="eyebrow">{course.title}. {step}</p>
	<h1>{lesson.title}</h1>
	<p class="lead">{lesson.summary}</p>
	{#if lesson.verse}
		<blockquote>
			{lesson.verse} <small>{m.learn_verse_credit({ ref: lesson.verse_ref })}</small>
		</blockquote>
	{/if}

	<div class="two">
		{#if lesson.points.length}
			<section>
				<h2>{m.learn_points()}</h2>
				<ol>
					{#each lesson.points as point (point)}<li>{point}</li>{/each}
				</ol>
			</section>
		{/if}
		{#if lesson.dates.length}
			<section>
				<h2>{m.learn_dates()}</h2>
				<dl>
					{#each lesson.dates as { when, text } (text)}
						<div>
							<dt>{when}</dt>
							<dd>{text}</dd>
						</div>
					{/each}
				</dl>
			</section>
		{/if}
		{#if lesson.places.length}
			<section>
				<h2>{m.learn_places()}</h2>
				<LessonMap places={lesson.places} />
			</section>
		{/if}
		{#if lesson.words.length}
			<section>
				<h2>{m.learn_words()}</h2>
				<dl>
					{#each lesson.words as { key, word, meaning } (key)}
						<div class="word">
							<dt>{word}</dt>
							<dd>{meaning}</dd>
						</div>
					{/each}
				</dl>
			</section>
		{/if}
	</div>

	{#if lesson.questions.length}
		<section class={['talk', { back: lesson.points.length }]}>
			<h2>{m.learn_talk()}</h2>
			<ol>
				{#each lesson.questions as question (question)}
					<li>
						{question}
						<div class="line"></div>
						<div class="line"></div>
						<div class="line"></div>
					</li>
				{/each}
			</ol>
		</section>
	{/if}
	{#if lesson.prayers.length}
		<section>
			<h2>{m.learn_pray()}</h2>
			{#each lesson.prayers as prayer (prayer)}<p>{prayer}</p>{/each}
		</section>
	{/if}
	{#if lesson.action}
		<section>
			<h2>{m.learn_action()}</h2>
			<p>{lesson.action}</p>
		</section>
	{/if}
</Sheet>

<style>
	.eyebrow {
		color: var(--muted);
	}
	.lead {
		margin-block-start: 0.4rem;
		font-size: 1.125em;
	}
	blockquote {
		margin: 1rem 0;
		padding-inline-start: 1rem;
		border-inline-start: 2px solid var(--gold);
		font: 400 1.15em / 1.45 var(--font-display);
	}
	small {
		display: block;
		color: var(--muted);
		font: 400 0.7em / 1.5 var(--font-sans);
	}
	h2 {
		margin-block: 1.1rem 0.4rem;
		font-size: 1.15em;
	}
	.two {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 0 2rem;
	}
	section {
		break-inside: avoid;
	}
	p,
	li {
		max-width: none;
	}
	ol {
		display: grid;
		gap: 0.3rem;
		padding-inline-start: 1.4rem;
		list-style: decimal;
	}
	dl div {
		display: grid;
		grid-template-columns: 3.5rem minmax(0, 1fr);
		gap: 0.75rem;
		margin-block-end: 0.3rem;
	}
	dl .word {
		display: block;
	}
	dt {
		font-weight: 700;
	}
	dd {
		margin: 0;
	}
	.word :is(dt, dd) {
		display: inline;
	}
	.word dt::after {
		content: ': ';
	}
	.talk {
		break-inside: auto;
	}
	/* The facts on the front, and room to write on the back. */
	@media print {
		.back {
			break-before: page;
		}
	}
	.talk li {
		break-inside: avoid;
	}
	.line {
		height: 1.9rem;
		border-block-end: 1px solid var(--border-strong);
	}
</style>

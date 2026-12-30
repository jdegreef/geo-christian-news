<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import LessonMap from '#lib/LessonMap.svelte';
	import Linked from '#lib/Linked.svelte';
	import Picture from '#lib/Picture.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { numbered } from '#lib/references.ts';
	import type { CourseCard, Lesson } from '#lib/types.ts';

	/**
	 * A step of a course, from its verse to its prayers, on a screen or on paper. Paper leaves
	 * out the photos inside the story, to save ink.
	 */
	let {
		kind,
		lesson,
		references,
		photos = false
	}: {
		kind: CourseCard['kind'];
		lesson: Lesson;
		references: ReturnType<typeof numbered>;
		photos?: boolean;
	} = $props();
	const group = $derived(kind === 'group');
</script>

{#if lesson.verse}
	<figure>
		<blockquote>{lesson.verse}</blockquote>
		<figcaption class="muted small">
			{m.learn_verse_credit({ ref: lesson.verse_ref })}
		</figcaption>
	</figure>
{/if}
{#if lesson.welcome}
	<section>
		<h2>{m.learn_welcome()}</h2>
		<p>{lesson.welcome}</p>
	</section>
{/if}
{#if lesson.read && group}
	<p class="read">{m.learn_read({ ref: lesson.read })}</p>
{/if}
<section>
	<h2>{group ? m.learn_explore() : m.learn_story()}</h2>
	{#each lesson.passages as passage (passage)}
		{#if passage.heading}<h3>{passage.heading}</h3>{/if}
		{#if photos && passage.photo}<Picture photo={passage.photo} />{/if}
		<p><Linked words={passage.text} /><Cite sources={passage.sources} {references} /></p>
	{/each}
</section>
{#if lesson.places.length}
	<section>
		<h2>{m.learn_places()}</h2>
		<LessonMap places={lesson.places} />
	</section>
{/if}
{#if lesson.dates.length}
	<section>
		<h2>{m.learn_dates()}</h2>
		<dl class="dates">
			{#each lesson.dates as { when, text, source } (text)}
				<dt>{when}</dt>
				<dd>{text}<Cite sources={[source]} {references} /></dd>
			{/each}
		</dl>
	</section>
{/if}
{#if lesson.words.length}
	<section>
		<h2>{m.learn_words()}</h2>
		<dl class="words">
			{#each lesson.words as { key, word, meaning } (key)}
				<dt><a href={localizeHref(`/glossary#${key}`)}>{word}</a></dt>
				<dd>{meaning}</dd>
			{/each}
		</dl>
	</section>
{/if}
{#if lesson.points.length}
	<section>
		<h2>{m.learn_points()}</h2>
		<ol>
			{#each lesson.points as point (point)}<li>{point}</li>{/each}
		</ol>
	</section>
{/if}
{#if lesson.read && !group}
	<p class="read">{m.learn_read_alone({ ref: lesson.read })}</p>
{/if}
{#if lesson.questions.length}
	<section>
		<h2>{group ? m.learn_talk() : m.learn_think()}</h2>
		<ol>
			{#each lesson.questions as question (question)}<li>{question}</li>{/each}
		</ol>
	</section>
{/if}
{#if lesson.prayers.length}
	<section class="pray">
		<h2>{m.learn_pray()}</h2>
		{#if lesson.prayers.length === 1}
			<p>{lesson.prayers[0]}</p>
		{:else}
			<ul>
				{#each lesson.prayers as prayer (prayer)}<li>{prayer}</li>{/each}
			</ul>
		{/if}
	</section>
{/if}
{#if lesson.action}
	<section>
		<h2>{m.learn_action()}</h2>
		<p>{lesson.action}</p>
	</section>
{/if}

<style>
	blockquote {
		margin: 0;
		font: 400 clamp(1.3rem, 2.4vw, 1.6rem) / 1.5 var(--font-display);
	}
	figure {
		padding-inline-start: 1.25rem;
		border-inline-start: 2px solid var(--gold);
	}
	figcaption {
		margin-block-start: 0.6rem;
	}
	h2 {
		margin-block-end: 0.75rem;
	}
	h3 {
		margin-block: 1.5rem 0.25rem;
	}
	h2 + h3 {
		margin-block-start: 0;
	}
	h3 + p {
		margin-block-start: 0;
	}
	p + p {
		margin-block-start: 1rem;
	}
	p,
	li {
		max-width: 62ch;
	}
	.read {
		font-weight: 600;
	}
	ol,
	ul {
		display: grid;
		gap: 0.75rem;
		padding-inline-start: 1.5rem;
		list-style: decimal;
	}
	ul {
		list-style: disc;
	}
	li::marker {
		color: var(--muted);
	}
	section {
		/* Holds a tall photo that sits beside the text. */
		display: flow-root;
	}
	dt {
		font: 600 1.0625rem / 1.5 var(--font-display);
	}
	dd {
		margin: 0;
	}
	.dates {
		display: grid;
		grid-template-columns: 5rem minmax(0, 1fr);
		gap: 0.6rem 1rem;
	}
	.dates dt {
		color: var(--hue-ochre);
	}
	.words dd {
		margin-block-end: 0.75rem;
	}
	.words a {
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 3px;
	}
</style>

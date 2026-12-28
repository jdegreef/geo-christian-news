<script lang="ts">
	import LessonText from '#lib/LessonText.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import References from '#lib/References.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { STEP } from '#lib/learn.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { numbered } from '#lib/references.ts';

	let { data } = $props();
	const course = $derived(data.course);
	const references = $derived(
		numbered(course.lessons.flatMap((l) => l.passages.flatMap((p) => p.sources)))
	);
</script>

<PageHead title={course.title} description={course.summary} listed={false} />
<Sheet back="/learn/{course.key}" label={course.title}>
	<h1>{course.title}</h1>
	<p class="lead">{course.summary}</p>
	{#each course.how as line (line)}<p>{line}</p>{/each}

	{#each course.lessons as lesson (lesson.number)}
		<section class={['step', course.kind]}>
			<p class="eyebrow">{STEP[course.kind]({ n: String(lesson.number) })}</p>
			<h2 class="title">{lesson.title}</h2>
			<LessonText kind={course.kind} {lesson} {references} />
			{#if lesson.leader.length}
				<section>
					<h2>{m.learn_leader()}</h2>
					<ul>
						{#each lesson.leader as note (note)}<li>{note}</li>{/each}
					</ul>
				</section>
			{/if}
		</section>
	{/each}
	<div class="step"><References {references} /></div>
</Sheet>

<style>
	.lead {
		font-size: 1.125rem;
	}
	h1 ~ p {
		margin-block-start: 0.6rem;
	}
	.eyebrow {
		color: var(--muted);
	}
	.step {
		margin-block-start: 2.5rem;
		padding-block-start: 1.5rem;
		border-block-start: 1px solid var(--border);
	}
	.step > :global(* + *) {
		margin-block-start: 1.1rem;
	}
	.step > .title {
		margin-block-start: 0.2rem;
		font-size: var(--fs-h1);
	}
	.step :global(h2:not(.title)) {
		margin-block-end: 0.35rem;
		font-size: var(--fs-h3);
	}
	.step :global(h3) {
		margin-block: 0.7rem 0.1rem;
		font-size: 1rem;
	}
	.step :global(blockquote) {
		font-size: 1.125rem;
	}
	.step :global(p),
	.step :global(li) {
		max-width: none;
	}
	ul {
		display: grid;
		gap: 0.4rem;
		padding-inline-start: 1.5rem;
		list-style: disc;
	}
	@media print {
		/* A week to a page, so that a leader can hand them out one at a time. */
		.group {
			break-before: page;
			padding-block-start: 0;
			border: 0;
		}
	}
</style>

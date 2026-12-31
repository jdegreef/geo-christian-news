<script lang="ts">
	import BookList from '#lib/BookList.svelte';
	import LessonText from '#lib/LessonText.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import Quiz from '#lib/Quiz.svelte';
	import References from '#lib/References.svelte';
	import { STEP, sourcesIn } from '#lib/learn.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { progress } from '#lib/progress.svelte.ts';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const course = $derived(data.course);
	const lesson = $derived(data.lesson);
	const photo = $derived(lesson.photo);
	const mine = progress(() => course.key);
	const done = $derived(mine.done.includes(lesson.number));
	const references = $derived(numbered(sourcesIn([lesson])));
	const path = $derived(`/learn/${course.key}`);
</script>

{#snippet words()}
	<p class="eyebrow">
		<a href={localizeHref(path)}>{course.title}</a>
		<span>{STEP[course.kind]({ n: String(lesson.number) })}</span>
	</p>
	<h1>{lesson.title}</h1>
	<p class="lead">{lesson.summary}</p>
{/snippet}

<PageHead title={lesson.title} description={lesson.summary} listed={false} photo={lesson.photo} />

{#key lesson.number}
	{#if photo}
		<PhotoHero photos={[photo]} folder="{PHOTOS}/{photo.folder}" children={words} />
	{:else}
		<section class="section band"><div class="col">{@render words()}</div></section>
	{/if}

	<article class="section col">
		<LessonText kind={course.kind} {lesson} {references} photos />

		{#if lesson.quiz.length}
			<section>
				<h2>{m.learn_check()}</h2>
				<Quiz questions={lesson.quiz} />
			</section>
		{/if}

		{#if lesson.leader.length}
			<details class="card">
				<summary>{m.learn_leader()}</summary>
				<ul>
					{#each lesson.leader as note (note)}<li>{note}</li>{/each}
				</ul>
				<p class="kit"><a href={localizeHref(`${path}/kit`)}>{m.learn_kit_open()}</a></p>
			</details>
		{/if}

		<section class="finish">
			{#if mine.ready}
				<button class="btn" onclick={() => mine.toggle(lesson.number)}>
					{done ? `✓ ${m.learn_done()}` : m.learn_mark_done()}
				</button>
				<p class="small muted">{m.learn_done_note()}</p>
			{/if}
		</section>

		<nav aria-label={course.title}>
			{#if data.previous}
				<a class="btn" href={localizeHref(`${path}/${data.previous.number}`)}>
					{m.learn_previous({ title: data.previous.title })}
				</a>
			{/if}
			{#if data.next}
				<a class="btn btn-primary" href={localizeHref(`${path}/${data.next.number}`)}>
					{m.learn_next({ title: data.next.title })}
				</a>
			{:else}
				<p>{m.learn_finished()} <a href={localizeHref('/learn')}>{m.learn_all()}</a></p>
			{/if}
		</nav>

		{#if lesson.country || lesson.books.length}
			<section>
				{#if lesson.country}
					<p>
						<a href={localizeHref(`/countries/${lesson.country.slug}`)}>
							{m.learn_about_country({ name: lesson.country.name })}
						</a>
					</p>
				{/if}
				{#if lesson.books.length}
					<h2>{m.learn_books_next()}</h2>
					<BookList books={lesson.books} />
				{/if}
			</section>
		{/if}

		<References {references} />
	</article>
{/key}

<style>
	.eyebrow {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1rem;
		margin-block-end: 0.5rem;
	}
	.eyebrow a {
		color: inherit;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	article {
		max-width: 48rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	article > :global(* + *) {
		margin-block-start: 2.75rem;
	}
	h2 {
		margin-block-end: 0.75rem;
	}
	summary {
		padding: 0.9rem 1.25rem;
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
		cursor: pointer;
	}
	details ul {
		display: grid;
		gap: 0.75rem;
		padding-block-end: 1.25rem;
		padding-inline: 2.5rem 1.25rem;
		list-style: disc;
	}
	.kit {
		padding: 0 1.25rem 1.25rem;
	}
	.finish {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem 1rem;
		/* The button comes with the script; keep its place. */
		min-height: 44px;
	}
	nav {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: 0.75rem;
	}
	nav > :global(:last-child) {
		margin-inline-start: auto;
	}
	p + h2 {
		margin-block-start: 2rem;
	}
</style>

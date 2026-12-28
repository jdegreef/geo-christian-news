<script lang="ts">
	import CourseCards from '#lib/CourseCards.svelte';
	import LinkCards from '#lib/LinkCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { READ } from '#lib/nav.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const quizzes = $derived(
		data.quizzes.map(({ key, title, summary, count }) => ({
			...{ path: `/learn/quizzes/${key}`, title, summary },
			label: m.learn_questions({ n: String(count) })
		}))
	);
	const sheets = $derived(
		data.sheets.map(({ key, title, summary, ages }) => ({
			...{ path: `/learn/family/${key}`, title, summary },
			label: m.learn_ages({ ages })
		}))
	);
	const lists = $derived(
		data.reading.map(({ key, title, summary, books }) => ({
			...{ path: `/learn/reading#${key}`, title, summary },
			label: m.learn_books({ n: String(books.length) })
		}))
	);
	const read = READ.map(({ path, label, intro }) => ({ path, title: label(), summary: intro() }));
</script>

<PageHead title={m.learn_title()} description={m.learn_intro()} listed={false} />

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.learn_title()}</h1>
				<p class="muted">{m.learn_intro()}</p>
			</div>
		</div>
		{#if data.courses.length}
			<h2>{m.learn_courses()}</h2>
			<p class="muted note">{m.learn_courses_intro()}</p>
			<CourseCards courses={data.courses} />
		{/if}
	</div>
</section>

<section class="section band" id="read">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.learn_pages()}</h2>
				<p class="muted">{m.learn_pages_intro()}</p>
			</div>
		</div>
		<LinkCards cards={read} />
	</div>
</section>

{#if quizzes.length}
	<section class="section" id="quizzes">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_quizzes()}</h2>
					<p class="muted">{m.learn_quizzes_intro()}</p>
				</div>
			</div>
			<LinkCards cards={quizzes} />
		</div>
	</section>
{/if}

{#if sheets.length}
	<section class="section band" id="family">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_family()}</h2>
					<p class="muted">{m.learn_family_intro()}</p>
				</div>
				<a href={localizeHref('/children')}>{m.children_title()}</a>
			</div>
			<LinkCards cards={sheets} />
		</div>
	</section>
{/if}

{#if lists.length}
	<section class="section" id="reading">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_reading()}</h2>
					<p class="muted">{m.learn_reading_intro()}</p>
				</div>
				<a href={localizeHref('/learn/reading')}>{m.learn_reading_see()}</a>
			</div>
			<LinkCards cards={lists} />
		</div>
	</section>
{/if}

<style>
	.note {
		margin-block: 0.25rem 1.5rem;
	}
</style>

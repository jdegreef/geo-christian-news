<script lang="ts">
	import CourseCards from '#lib/CourseCards.svelte';
	import LinkCards from '#lib/LinkCards.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import { READ } from '#lib/nav.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { everyCourse } from '#lib/progress.svelte.ts';
	import { PHOTOS } from '#lib/site.ts';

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
	const full = $derived(data.courses.filter(({ kind }) => kind === 'course'));
	const short = $derived(data.courses.filter(({ kind }) => kind !== 'course'));
	const hero = $derived(data.photo);
	const mine = everyCourse();
	const started = $derived(
		data.courses
			.map((course) => ({ ...course, done: mine.done(course.key) }))
			.filter(({ done, count }) => done > 0 && done < count)
			.map(({ key, title, summary, done, count }) => ({
				...{ path: `/learn/${key}`, title, summary },
				label: m.learn_done_count({ n: String(done), total: String(count) })
			}))
	);
	const read = READ.map(({ path, label, intro }) => ({ path, title: label(), summary: intro() }));
</script>

<PageHead title={m.learn_title()} description={m.learn_intro()} listed={false} photo={hero} />

{#snippet words()}
	<h1>{m.learn_title()}</h1>
	<p class="lead">{m.learn_intro()}</p>
{/snippet}
{#if hero}
	<PhotoHero photos={[hero]} folder="{PHOTOS}/{hero.folder}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

{#if started.length}
	<section class="section">
		<div class="col">
			<div class="section-head"><h2>{m.learn_go_on()}</h2></div>
			<LinkCards cards={started} />
		</div>
	</section>
{/if}

{#if data.paths.length}
	<section class="section" id="paths">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_start()}</h2>
					<p class="muted">{m.learn_start_intro()}</p>
				</div>
			</div>
			<PictureCards guides={data.paths} under="/learn/paths" narrow />
		</div>
	</section>
{/if}

{#if full.length}
	<section class="section band" id="courses">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_full()}</h2>
					<p class="muted">{m.learn_full_intro()}</p>
				</div>
			</div>
			<CourseCards courses={full} />
		</div>
	</section>
{/if}

{#if short.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_courses()}</h2>
					<p class="muted">{m.learn_courses_intro()}</p>
				</div>
			</div>
			<CourseCards courses={short} />
		</div>
	</section>
{/if}

{#if data.words}
	<section class="section band">
		<div class="col glossary">
			<div>
				<h2>{m.glossary_title()}</h2>
				<p>{m.glossary_intro()}</p>
			</div>
			<a class="btn btn-primary" href={localizeHref('/glossary')}>{m.glossary_open()}</a>
		</div>
	</section>
{/if}

<section class="section">
	<div class="col glossary">
		<div>
			<h2>{m.churches_title()}</h2>
			<p>{m.churches_intro()}</p>
		</div>
		<a class="btn" href={localizeHref('/churches')}>{m.churches_more()}</a>
	</div>
</section>

<section class="section" id="read">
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
	<section class="section band" id="quizzes">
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
	<section class="section" id="family">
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
	<section class="section band" id="reading">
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
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.glossary {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 1rem 2rem;
	}
	.glossary p {
		margin-block-start: 0.4rem;
	}
</style>

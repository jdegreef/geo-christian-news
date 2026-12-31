<script lang="ts">
	import DownloadButton from '#lib/DownloadButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import SlidePreview from '#lib/SlidePreview.svelte';
	import { STEP } from '#lib/learn.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { lessonSlides, lessonSources } from '#lib/slides/lesson.ts';
	import { slidesAsPowerPoint } from '#lib/slides/powerpoint.ts';
	import type { Lesson } from '#lib/types.ts';

	let { data } = $props();
	const course = $derived(data.course);
	const title = $derived(m.learn_kit_title({ title: course.title }));
	const href = (page: string) => localizeHref(`/learn/${course.key}/${page}`);

	/** The slides drawn so far: a part's are drawn when a reader first opens them. */
	let opened = $state<Record<number, boolean>>({});

	const file = (lessons: Lesson[], name: string) =>
		slidesAsPowerPoint(name, [
			...lessons.flatMap((lesson) => lessonSlides(course, lesson)),
			...lessonSources(lessons)
		]);

	const PLAN = [
		{ minutes: 10, text: m.learn_kit_plan_welcome },
		{ minutes: 5, text: m.learn_kit_plan_read },
		{ minutes: 20, text: m.learn_kit_plan_story },
		{ minutes: 20, text: m.learn_kit_plan_talk },
		{ minutes: 5, text: m.learn_kit_plan_pray }
	];
	/** A day of prayer or a short lesson does not fill an hour. */
	const hour = $derived(course.kind === 'course' || course.kind === 'group');
</script>

<PageHead {title} description={m.learn_kit_intro()} listed={false} />

<section class="section band">
	<div class="col">
		<p class="eyebrow"><a href={localizeHref(`/learn/${course.key}`)}>{course.title}</a></p>
		<h1>{title}</h1>
		<p class="intro">{m.learn_kit_intro()}</p>
		<div class="actions">
			<DownloadButton
				label={m.learn_kit_all_slides()}
				file="{course.key}.pptx"
				make={() => file(course.lessons, course.title)}
				solid
			/>
			<a class="btn" href={href('print')}>{m.learn_print_course()}</a>
		</div>
		<p class="small muted">{m.learn_kit_note()}</p>
	</div>
</section>

{#if hour}
	<section class="section">
		<div class="col">
			<h2>{m.learn_kit_plan()}</h2>
			<ol class="plan">
				{#each PLAN as { minutes, text } (text)}
					<li><b>{m.learn_kit_minutes({ n: String(minutes) })}</b> {text()}</li>
				{/each}
			</ol>
		</div>
	</section>
{/if}

<section class={['section', { band: hour }]}>
	<div class="col">
		<h2>{m.learn_kit_parts()}</h2>
		<ol class="parts">
			{#each course.lessons as lesson (lesson.number)}
				{const step = $derived(STEP[course.kind]({ n: String(lesson.number) }))}
				{const about = $derived(`${step}, ${lesson.title}`)}
				<li class="card" id="part-{lesson.number}">
					<p class="eyebrow muted">{step}</p>
					<h3><a href={href(String(lesson.number))}>{lesson.title}</a></h3>
					<p>{lesson.aim || lesson.summary}</p>
					<div class="actions">
						<DownloadButton
							label={m.learn_kit_slides()}
							file="{course.key}-{lesson.number}.pptx"
							make={() => file([lesson], lesson.title)}
						/>
						<a
							class="btn"
							href={href(`${lesson.number}/handout`)}
							aria-label="{m.learn_kit_handout()}: {about}"
						>
							{m.learn_kit_handout()}
						</a>
					</div>
					{#if lesson.leader.length || lesson.questions.length}
						<div class="two">
							{#if lesson.leader.length}
								<section>
									<h4>{m.learn_leader()}</h4>
									<ul>
										{#each lesson.leader as note (note)}<li>{note}</li>{/each}
									</ul>
								</section>
							{/if}
							{#if lesson.questions.length}
								<section>
									<h4>{m.learn_talk()}</h4>
									<ol>
										{#each lesson.questions as question (question)}<li>{question}</li>{/each}
									</ol>
								</section>
							{/if}
						</div>
					{/if}
					<details
						ontoggle={(event) => {
							if (event.currentTarget.open) opened[lesson.number] = true;
						}}
					>
						<summary>{m.learn_kit_preview()}<span class="unseen">: {about}</span></summary>
						{#if opened[lesson.number]}
							<ol class="slides">
								{#each lessonSlides(course, lesson) as slide, i (i)}
									<li><SlidePreview {slide} width={800} /></li>
								{/each}
							</ol>
						{/if}
					</details>
				</li>
			{/each}
		</ol>
	</div>
</section>

<style>
	.intro {
		margin-block: 1rem 1.5rem;
		font-size: 1.125rem;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		margin-block: 1rem;
	}
	.plan {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(11rem, 100%), 1fr));
		gap: 1.5rem;
		margin-block-start: 1.25rem;
	}
	.plan b {
		display: block;
		color: var(--hue-ochre);
		font: 600 var(--fs-h3) / 1.4 var(--font-display);
	}
	.parts {
		display: grid;
		gap: 1.5rem;
		margin-block-start: 1.25rem;
	}
	.parts > li {
		padding: 1.5rem;
		/* Clear of the menu bar when a link leads here. */
		scroll-margin-block-start: 5.5rem;
	}
	h3 {
		margin-block: 0.35rem 0.4rem;
		font-size: var(--fs-h2);
	}
	h4 {
		margin-block-end: 0.5rem;
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	.two {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(20rem, 100%), 1fr));
		gap: 1.5rem 3rem;
		margin-block: 1.5rem 1rem;
	}
	.two :is(ul, ol) {
		display: grid;
		gap: 0.5rem;
		padding-inline-start: 1.4rem;
		list-style: disc;
	}
	.two ol {
		list-style: decimal;
	}
	summary {
		min-height: 44px;
		padding-block: 0.6rem;
		color: var(--accent);
		font-weight: 600;
		cursor: pointer;
	}
	.slides {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(18rem, 100%), 1fr));
		gap: 1rem;
	}
</style>

<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import { STEP, length } from '#lib/learn.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { progress } from '#lib/progress.svelte.ts';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const course = $derived(data.course);
	const mine = progress(() => course.key);
	const next = $derived(
		mine.done.length ? data.steps.find(({ number }) => !mine.done.includes(number)) : undefined
	);
	const href = (page: number | string) => localizeHref(`/learn/${course.key}/${page}`);
</script>

{#snippet words()}
	<p class="eyebrow">{length(course)}</p>
	<h1>{course.title}</h1>
	<p class="lead">{course.summary}</p>
{/snippet}

<PageHead title={course.title} description={course.summary} listed={false} photo={course.photo} />
{#if course.photo}
	<PhotoHero photos={[course.photo]} folder="{PHOTOS}/{course.photo.folder}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

<div class="section col layout">
	<section class="how">
		<h2>{m.learn_how()}</h2>
		{#each course.how as line (line)}<p>{line}</p>{/each}
		<p class="actions">
			<a class="btn btn-primary" href={href(next?.number ?? 1)}>
				{next ? m.learn_continue({ title: next.title }) : m.learn_begin()}
			</a>
			<a class="btn" href={href('kit')}>{m.learn_kit()}</a>
			<a class="btn" href={href('print')}>{m.learn_print_course()}</a>
		</p>
	</section>

	<section>
		<h2>{m.learn_contents()}</h2>
		<p class="small muted" role="status">
			{#if mine.done.length}
				{m.learn_done_count({ n: String(mine.done.length), total: String(course.count) })}.
			{/if}
			{m.learn_done_note()}
		</p>
		<ol>
			{#each data.steps as { number, title, summary } (number)}
				{const done = $derived(mine.done.includes(number))}
				<li>
					<span class={['number', { done }]} aria-hidden="true">{done ? '✓' : number}</span>
					<div>
						<h3>
							<a href={href(number)}>
								<span class="unseen">{STEP[course.kind]({ n: String(number) })}:</span>
								{title}
							</a>
							{#if done}<span class="unseen">({m.learn_done()})</span>{/if}
						</h3>
						<p class="muted">{summary}</p>
					</div>
				</li>
			{/each}
		</ol>
		<p class="all"><a href={localizeHref('/learn')}>{m.learn_all()}</a></p>
	</section>
</div>

<style>
	.layout {
		display: grid;
		gap: 3rem;
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 20rem minmax(0, 1fr);
			gap: 5rem;
		}
		.how {
			position: sticky;
			inset-block-start: 5.5rem;
			align-self: start;
		}
	}
	.how p {
		margin-block-start: 0.9rem;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
	}
	h2 + .small {
		margin-block: 0.35rem 1rem;
	}
	li {
		display: grid;
		grid-template-columns: 2.5rem minmax(0, 1fr);
		gap: 1rem;
		padding-block: 0.9rem;
		border-block-start: 1px solid var(--border);
	}
	.number {
		display: grid;
		place-items: center;
		width: 2.5rem;
		height: 2.5rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-pill);
		font: 600 1rem / 1 var(--font-display);
	}
	.done {
		border-color: var(--hue-cypress);
		background: var(--hue-cypress-soft);
		color: var(--hue-cypress);
	}
	.all {
		margin-block-start: 2rem;
	}
</style>

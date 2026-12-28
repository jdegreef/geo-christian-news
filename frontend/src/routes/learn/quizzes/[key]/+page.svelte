<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import Quiz from '#lib/Quiz.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const quiz = $derived(data.quiz);
</script>

<PageHead title={quiz.title} description={quiz.summary} listed={false} />
<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<p class="eyebrow">{m.learn_quizzes()}</p>
				<h1>{quiz.title}</h1>
				<p class="muted">{quiz.summary} {m.learn_quizzes_intro()}</p>
			</div>
		</div>
		{#key quiz.key}
			<h2 class="unseen">{m.learn_questions({ n: String(quiz.questions.length) })}</h2>
			<Quiz questions={quiz.questions} />
		{/key}
	</div>
</section>
<section class="section band">
	<div class="col">
		<h2>{m.learn_quiz_more()}</h2>
		<ul>
			{#each data.others as { key, title } (key)}
				<li><a class="btn" href={localizeHref(`/learn/quizzes/${key}`)}>{title}</a></li>
			{/each}
		</ul>
		<p><a href={localizeHref('/learn')}>{m.learn_all()}</a></p>
	</div>
</section>

<style>
	.eyebrow {
		color: var(--muted);
	}
	h1 {
		margin-block: 0.4rem;
	}
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
		margin-block: 1.25rem 2rem;
	}
</style>

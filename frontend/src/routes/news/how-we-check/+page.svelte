<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { hasSection } from '#lib/languages.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
</script>

<!-- Every line here describes what the news desk does today. Out of search engines, like the news. -->
<PageHead title={m.check_title()} description={m.check_intro()} listed={false} />
<div class="section col">
	<h1>{m.check_title()}</h1>
	<p class="lead">{m.check_intro()}</p>

	<h2>{m.check_choose_h()}</h2>
	<p>{m.check_choose_1()}</p>
	<p>{m.check_choose_2()}</p>

	<h3>{m.check_sources_h()}</h3>
	<ul>
		{#each data.sources as source (source.url)}
			<li>
				<a href={source.url}>{source.name}</a>{#if source.is_index}, {m.check_index()}{/if}
			</li>
		{/each}
	</ul>
	<p>{m.check_sources_note()}</p>

	<h2>{m.check_draft_h()}</h2>
	<p>{m.check_draft_1()}</p>
	<p>{m.check_draft_2()}</p>

	<h2>{m.check_safe_h()}</h2>
	<p>{m.check_safe()}</p>

	<h2>{m.check_photos_h()}</h2>
	<p>{m.check_photos()}</p>

	<h2>{m.check_review_h()}</h2>
	<p>{m.check_review()}</p>

	<h2>{m.check_correct_h()}</h2>
	<p>{m.check_correct_1()}</p>
	<p>
		{m.check_correct_2()}
		<a href={localizeHref('/report?page=/news')}>{m.report_title()}</a>
	</p>

	{#if hasSection('/news', getLocale())}
		<p class="back"><a href={localizeHref('/news')}>{m.news_all()}</a></p>
	{/if}
</div>

<style>
	p,
	ul {
		max-width: 42rem;
		margin-block-end: 1rem;
	}
	.lead {
		margin-block: 0.75rem 0;
		font-size: 1.125rem;
	}
	h2 {
		margin-block: 2.25rem 0.6rem;
	}
	h3 {
		margin-block: 1.5rem 0.5rem;
	}
	ul {
		padding-inline-start: 1.25rem;
		list-style: disc;
	}
	li {
		margin-block-end: 0.3rem;
	}
	/* Some are followed by other words, where colour alone would not show a link. */
	li a {
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 3px;
	}
	.back {
		margin-block-start: 2.25rem;
	}
</style>

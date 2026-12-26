<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
</script>

<!-- Out of search engines until the owner decides there is enough news to list. -->
<PageHead title={m.news_title()} description={m.news_intro()} listed={false} />
<div class="section col">
	<h1>{m.news_title()}</h1>
	<p class="muted">
		{m.news_intro()}
		<a href={localizeHref('/news/how-we-check')}>{m.check_link()}</a>
	</p>
	<div class="stories">
		{#if data.stories.length}
			<StoryList stories={data.stories} places heading="h2" />
		{:else}
			<p>{m.news_none()} <a href={localizeHref('/countries')}>{m.home_explore()}</a></p>
		{/if}
	</div>
</div>

<style>
	.stories {
		margin-block-start: 2rem;
	}
</style>

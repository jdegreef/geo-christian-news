<script lang="ts">
	import { onMount } from 'svelte';
	import CopyButton from '#lib/CopyButton.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import StoryText from '#lib/StoryText.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_HOST } from '#lib/site.ts';

	let { data } = $props();
	const story = $derived(data.story);
	const address = $derived(`https://${SITE_HOST}${localizeHref(`/news/${story.key}`)}`);

	// Phones can hand the link straight to WhatsApp and the rest. Many computers can't.
	let canShare = $state(false);
	onMount(() => (canShare = 'share' in navigator));
	async function share() {
		try {
			await navigator.share({ title: story.headline, url: address });
		} catch {
			// The reader closed the share sheet, or it didn't open: the copy button is beside it.
		}
	}
</script>

<!-- Out of search engines, like the list of news, until the owner decides there is enough. -->
<PageHead
	title={story.headline}
	description={story.summary}
	published={story.date}
	listed={false}
/>
<div class="section col">
	<StoryText {story} places heading="h1" />
	<div class="actions no-print">
		{#if canShare}<button class="btn" onclick={share}>{m.share_send()}</button>{/if}
		<CopyButton text={address} label={m.news_copy_link()} />
	</div>
	<p class="links small">
		<a href={localizeHref('/news')}>{m.news_all()}</a>
		<a href={localizeHref('/news/how-we-check')}>{m.check_link()}</a>
	</p>
</div>

<style>
	.actions,
	.links {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		margin-block-start: 2rem;
	}
	.links {
		gap: 0.5rem 1.5rem;
	}
</style>

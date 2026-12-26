<script lang="ts">
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { Words } from '#lib/types.ts';

	/** Words in which the first mention of anything we have an article on leads to it. */
	let { words }: { words: Words } = $props();
</script>

{#each words as { text, article }, i (i)}{#if article}<a
			href={localizeHref(`/articles/${article}`)}
		>
			{text}
		</a>{:else}{text}{/if}{/each}

<style>
	/* Colour alone would not show a link among other words. */
	a {
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}
</style>

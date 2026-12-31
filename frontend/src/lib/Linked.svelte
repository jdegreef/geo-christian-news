<script lang="ts">
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { Words } from '#lib/types.ts';

	/**
	 * Words in which the first mention of anything we have an article on leads to it, and the
	 * first use of a church word leads to its meaning in the glossary.
	 */
	let { words }: { words: Words } = $props();
</script>

{#each words as { text, article, word }, i (i)}{#if article}<a
			href={localizeHref(`/articles/${article}`)}
		>
			{text}
		</a>{:else if word}<a
			class="word"
			href={localizeHref(`/glossary#${word.key}`)}
			title={word.meaning}
		>
			{text}
		</a>{:else}{text}{/if}{/each}

<style>
	/* Colour alone would not show a link among other words. */
	a {
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}
	/* Quieter than an article: a help for those who want it, out of the way of those who don't. */
	.word {
		color: inherit;
		text-decoration: underline dotted 1px var(--muted);
		text-underline-offset: 0.2em;
	}
	.word:hover {
		color: var(--accent);
	}
	@media print {
		.word {
			text-decoration: none;
		}
	}
</style>

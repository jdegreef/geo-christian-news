<script lang="ts">
	import StoryText from '#lib/StoryText.svelte';
	import type { Story } from '#lib/types.ts';

	/** `places`: name each story's countries. `heading`: the level that fits the page. */
	let {
		stories,
		places = false,
		heading = 'h3'
	}: { stories: Story[]; places?: boolean; heading?: 'h2' | 'h3' } = $props();
</script>

<ul>
	{#each stories as story (story.key)}
		<li class="card"><StoryText {story} {places} {heading} /></li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		gap: 1rem;
	}
	li {
		padding: 1.25rem;
	}
</style>

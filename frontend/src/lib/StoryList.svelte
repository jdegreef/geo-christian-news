<script lang="ts">
	import StoryCard from '#lib/StoryCard.svelte';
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
		<li><StoryCard {story} {places} {heading} /></li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(18rem, 100%), 1fr));
		gap: 1.5rem;
	}
</style>

<script lang="ts">
	import { dayName } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { Prayer } from '#lib/types.ts';

	let {
		prayers,
		today,
		linkable = false
	}: {
		prayers: Prayer[];
		today: number;
		/** Give each day an id. Only for a page with one country on it. */
		linkable?: boolean;
	} = $props();
</script>

<ol>
	{#each prayers as prayer (prayer.weekday)}
		{const now = $derived(prayer.weekday === today)}
		<li
			class={['card', { now }]}
			id={linkable ? `prayer-${prayer.weekday}` : undefined}
			aria-current={now ? 'date' : undefined}
		>
			<p class="eyebrow">{dayName(prayer.weekday)}{now ? `, ${m.today()}` : ''}</p>
			<h3>{prayer.title}</h3>
			<p>{prayer.text}</p>
		</li>
	{/each}
</ol>

<style>
	ol {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	li {
		padding: 1.25rem;
	}
	.eyebrow {
		color: var(--muted);
	}
	h3 {
		margin-block: 0.25rem 0.4rem;
	}
	.now {
		background: var(--hue-oxblood-soft);
		border-color: var(--hue-oxblood);
	}
	.now .eyebrow {
		color: var(--hue-oxblood);
	}
</style>

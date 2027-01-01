<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { dayName } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead title="{m.persecution_week()}. {m.persecution_title()}" listed={false} />
<Sheet back="/persecution/pray" label={m.persecution_week()}>
	<p class="eyebrow">{m.persecution_title()}</p>
	<h1>{m.persecution_week()}</h1>
	{#each data.week as { title, text, read }, weekday (title)}
		<section>
			<h2><span>{dayName(weekday)}.</span> {title}</h2>
			<p>{text}</p>
			<p class="muted small">{m.persecution_read({ verse: read })}</p>
		</section>
	{/each}
</Sheet>

<style>
	section {
		break-inside: avoid;
		margin-block-start: 0.85rem;
	}
	h1 {
		font-size: 2rem;
	}
	h2 {
		font-size: 1.1rem;
	}
	h2 span {
		color: var(--muted);
	}
	p {
		max-width: none;
	}
</style>

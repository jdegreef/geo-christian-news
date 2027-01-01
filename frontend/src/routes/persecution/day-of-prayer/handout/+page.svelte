<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const day = $derived(data.day);
</script>

<PageHead title="{m.persecution_day_heading()}: {m.persecution_day_handout()}" listed={false} />
<Sheet back="/persecution/day-of-prayer" label={m.persecution_day_heading()} more="/persecution">
	<h1>{m.persecution_day_heading()}</h1>
	<p>{day.about.text}</p>
	<h2>{m.persecution_day_order()}</h2>
	<ol>
		{#each day.steps as { minutes, title, text } (title)}
			<li>
				<b>{title}</b> <span class="muted">({m.learn_kit_minutes({ n: String(minutes) })})</span>
				<br />{text}
			</li>
		{/each}
	</ol>
	<section class="children">
		<h2>{m.persecution_day_children()}: {day.children.title}</h2>
		<p>{day.children.text}</p>
		<ul>
			{#each day.children.ask as question (question)}<li>{question}</li>{/each}
		</ul>
		<p><b>{m.persecution_day_make()}.</b> {day.children.make}</p>
		<p><b>{m.nav_pray()}.</b> {day.children.pray}</p>
	</section>
	<p class="small muted">
		{m.sources()}: {[
			...new Set([...day.about.sources, ...day.children.sources].map((s) => s.publisher))
		].join('; ')}
	</p>
</Sheet>

<style>
	h2 {
		margin-block: 1.1rem 0.4rem;
		font-size: 1.15rem;
	}
	p {
		max-width: none;
		margin-block-start: 0.4rem;
	}
	ol,
	ul {
		display: grid;
		gap: 0.45rem;
		padding-inline-start: 1.3rem;
		list-style: decimal;
	}
	ul {
		margin-block: 0.5rem;
		list-style: disc;
	}
	.children {
		break-inside: avoid;
	}
</style>

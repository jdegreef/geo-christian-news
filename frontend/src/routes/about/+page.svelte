<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	const promises = [
		{ hue: 'indigo', title: m.about_sources_h, text: m.about_sources },
		{ hue: 'ochre', title: m.about_disagree_h, text: m.about_disagree },
		{ hue: 'cypress', title: m.about_news_h, text: m.about_news, more: '/news/how-we-check' },
		{ hue: 'oxblood', title: m.about_safe_h, text: m.about_safe }
	];
</script>

<PageHead title={m.about_title()} description={m.about_intro()} />
<div class="section col">
	<h1>{m.about_title()}</h1>
	<p class="lead">{m.about_intro()}</p>
	<ul>
		{#each promises as promise (promise.hue)}
			<li style:--ink="var(--hue-{promise.hue})" style:--ground="var(--hue-{promise.hue}-soft)">
				<h2>{promise.title()}</h2>
				<p>{promise.text()}</p>
				{#if promise.more}
					<p class="more"><a href={localizeHref(promise.more)}>{m.check_link()}</a></p>
				{/if}
			</li>
		{/each}
	</ul>
</div>

<style>
	.lead {
		margin-block: 0.75rem 2rem;
		font-size: 1.125rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(24rem, 100%), 1fr));
		gap: 1rem;
	}
	li {
		padding: 1.5rem;
		border-radius: var(--radius-card);
		background: var(--ground);
	}
	h2 {
		margin-block-end: 0.5rem;
		color: var(--ink);
	}
	.more {
		margin-block-start: 0.5rem;
	}
</style>

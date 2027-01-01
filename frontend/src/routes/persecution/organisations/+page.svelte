<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
</script>

<PageHead
	title={m.persecution_groups_title()}
	description={m.persecution_groups_intro()}
	listed={data.found.finished}
/>

<div class="section col">
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{m.persecution_groups_title()}</h1>
	<p class="intro">{m.persecution_groups_intro()}</p>
	{#each data.found.groups as group (group.title)}
		<h2>{group.title}</h2>
		<ul class="groups">
			{#each group.items as { name, text, sources } (name)}
				<li class="card">
					<h3>{name}</h3>
					<p>{text}</p>
					<SourceLine {sources} />
				</li>
			{/each}
		</ul>
	{/each}
</div>
<section class="section band">
	<div class="col">
		<h2>{m.persecution_groups_ask()}</h2>
		<ol>
			{#each data.found.questions as question (question)}<li>{question}</li>{/each}
		</ol>
	</div>
</section>

<style>
	.intro {
		margin-block: 0.75rem 2.5rem;
		font-size: 1.125rem;
	}
	h2 {
		margin-block-end: 1rem;
	}
	.groups {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(21rem, 100%), 1fr));
		gap: 1rem;
		margin-block-end: 3rem;
	}
	.card {
		display: grid;
		align-content: start;
		gap: 0.5rem;
		padding: 1.25rem 1.4rem;
	}
	ol {
		display: grid;
		gap: 0.6rem;
		padding-inline-start: 1.4rem;
		font-size: 1.0625rem;
		list-style: decimal;
	}
</style>

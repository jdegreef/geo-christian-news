<script lang="ts">
	import { page } from '$app/state';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
</script>

<PageHead listed={false} />
<section class="section">
	<div class="col">
		<h1>{page.status === 404 ? m.not_found() : m.unavailable()}</h1>
		{#if page.status === 404}
			<p class="muted">{m.not_found_help()}</p>
			<div class="actions">
				<a class="btn btn-primary" href={localizeHref('/countries')}>{m.see_countries()}</a>
				<a class="btn" href={localizeHref('/search')}>{m.search()}</a>
				<a class="btn" href={localizeHref('/')}>{m.home()}</a>
			</div>
		{:else}
			<div class="actions">
				<a class="btn btn-primary" href={localizeHref('/')}>{m.home()}</a>
			</div>
		{/if}
	</div>
</section>

<style>
	p {
		margin-block-start: 0.75rem;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 1.5rem;
	}
</style>

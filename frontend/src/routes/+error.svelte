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
		<a class="btn btn-primary" href={localizeHref('/')}>{m.home()}</a>
	</div>
</section>

<style>
	a {
		margin-block-start: 1.5rem;
	}
</style>

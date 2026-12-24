<script lang="ts">
	import { page } from '$app/state';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
</script>

<svelte:head><title>{m.site_name()}</title></svelte:head>
<section class="band">
	<div class="in">
		<h2>{page.status === 404 ? m.not_found() : m.unavailable()}</h2>
		<a href={localizeHref('/')}>{m.home()}</a>
	</div>
</section>

<script lang="ts">
	import '@fontsource/alegreya-sans/400.css';
	import '@fontsource/alegreya-sans/500.css';
	import '@fontsource/alegreya-sans/700.css';
	import '@fontsource/alegreya-sans/800.css';
	import '../app.css';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { children } = $props();
</script>

<header class="deep">
	<div class="in"><a href={localizeHref('/')}>{m.site_name()}</a></div>
</header>
<main>{@render children()}</main>

<style>
	header {
		padding: 10px max(5vw, 16px);
		border-block-end: 1px solid #6271c9;
	}
	a {
		display: inline-block;
		padding-block: 8px;
		font-weight: 800;
		text-decoration: none;
	}
</style>

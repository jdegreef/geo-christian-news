<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
</script>

<picture>
	<source srcset="/logo/logo-one-line-on-dark.svg" media="(prefers-color-scheme: dark)" />
	<img src="/logo/logo-one-line-on-light.svg" alt={m.site_name()} width="263" height="36" />
</picture>

<style>
	img {
		display: block;
		max-width: 100%;
		height: auto;
	}
</style>

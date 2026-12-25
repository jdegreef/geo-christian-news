<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Photo } from '#lib/types.ts';

	let { photo }: { photo: Photo } = $props();
</script>

{m.photo_by()}
<a href={photo.source_url}>{photo.credit}</a>,
{#if photo.license_url}<a href={photo.license_url}>{photo.license}</a>{:else}{photo.license}{/if}

<style>
	a {
		color: inherit;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
</style>

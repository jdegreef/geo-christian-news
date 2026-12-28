<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Photo } from '#lib/types.ts';

	/** `library`: say that the photo is not of the event beside it. */
	let { photo, library = false }: { photo: Photo; library?: boolean } = $props();
</script>

{library ? m.news_photo_by() : m.photo_by()}
<a href={photo.source_url}>{photo.credit}</a>,
{#if photo.license_url}<a href={photo.license_url}>{photo.license}</a>{:else}{photo.license}{/if}

<style>
	a {
		color: inherit;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
</style>

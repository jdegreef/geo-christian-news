<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import Moments from '#lib/persecution/Moments.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
</script>

<PageHead
	title="{m.persecution_history()}. {m.persecution_title()}"
	description={m.persecution_history_intro()}
	listed={data.finished}
	photo={data.photo}
/>

{#snippet opening()}
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{m.persecution_history()}</h1>
	<p class="lead">{m.persecution_history_intro()}</p>
{/snippet}

{#if data.photo}
	<PhotoHero photos={[data.photo]} folder="{PHOTOS}/{data.photo.folder}" children={opening} />
{:else}
	<section class="section band"><div class="col">{@render opening()}</div></section>
{/if}

<section class="section">
	<div class="col"><Moments moments={data.history} /></div>
</section>
<section class="section band">
	<div class="col">
		<div class="section-head"><h2>{m.persecution_witnesses()}</h2></div>
		<PictureCards guides={data.witnesses} under="/articles" />
	</div>
</section>

<style>
	.eyebrow a {
		color: inherit;
	}
</style>

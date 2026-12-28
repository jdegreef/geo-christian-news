<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead
	title={m.worship_title()}
	description={m.worship_intro()}
	listed={data.pages.some((p) => p.finished)}
/>

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.worship_title()}</h1>
				<p class="muted">{m.worship_intro()}</p>
			</div>
		</div>
		<PictureCards guides={data.pages} under="/worship" heading="h2" />
	</div>
</section>

<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead
	title={m.essays_title()}
	description={m.essays_intro()}
	listed={data.essays.some((e) => e.finished)}
/>

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.essays_title()}</h1>
				<p class="muted">{m.essays_intro()}</p>
			</div>
		</div>
		<PictureCards guides={data.essays} under="/photo-essays" heading="h2" />
	</div>
</section>

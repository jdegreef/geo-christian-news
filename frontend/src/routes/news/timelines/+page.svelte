<script lang="ts">
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import TraditionCards from '#lib/TraditionCards.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead title={m.timelines_title()} description={m.timelines_intro()} listed={false} />
<div class="section col">
	<div class="section-head">
		<div>
			<h1>{m.timelines_title()}</h1>
			<p class="muted">{m.timelines_intro()}</p>
		</div>
	</div>
	<TraditionCards guides={data.timelines} under="/news/timelines" heading="h2" />
</div>
<div class="band"><NewsMore /></div>

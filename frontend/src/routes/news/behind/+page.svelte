<script lang="ts">
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import TraditionCards from '#lib/TraditionCards.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead title={m.behind_title()} description={m.behind_intro()} listed={false} />
<div class="section col">
	<div class="section-head">
		<div>
			<h1>{m.behind_title()}</h1>
			<p class="muted">{m.behind_intro()}</p>
		</div>
	</div>
	<TraditionCards guides={data.guides} heading="h2" />
</div>
<div class="band"><NewsMore /></div>

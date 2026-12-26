<script lang="ts">
	import ChildrensCards from '#lib/ChildrensCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead
	title={m.children_title()}
	description={m.children_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.children_title()}</h1>
				<p class="muted">{m.children_intro()}</p>
			</div>
		</div>
		<ChildrensCards countries={data.countries} />
	</div>
</section>

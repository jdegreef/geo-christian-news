<script lang="ts">
	import CountryCards from '#lib/CountryCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead
	title={m.nav_countries()}
	description={m.countries_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.nav_countries()}</h1>
				<p class="muted">{m.countries_intro()}</p>
			</div>
		</div>
		<CountryCards countries={data.countries} heading="h2" />
	</div>
</section>

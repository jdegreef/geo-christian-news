<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PrayerWeek from '#lib/PrayerWeek.svelte';
	import { localWeekday } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const weekday = localWeekday(() => data.weekday);
</script>

<PageHead
	title={m.nav_pray()}
	description={m.pray_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
<div class="section col">
	<h1>{m.nav_pray()}</h1>
	<p class="muted">{m.pray_intro()}</p>
	{#each data.countries as country (country.slug)}
		<section>
			<div class="section-head">
				<h2>{m.pray_for({ name: country.name })}</h2>
				<a href={localizeHref(`/countries/${country.slug}`)}>
					{m.about_country({ name: country.name })}
				</a>
			</div>
			<PrayerWeek prayers={country.prayers} today={weekday.current} />
		</section>
	{/each}
</div>

<style>
	section {
		margin-block-start: 2.5rem;
	}
</style>

<script lang="ts">
	import Compare from '#lib/Compare.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
</script>

<svelte:head>
	<title>{m.site_name()}</title>
	<meta name="description" content={m.home_intro()} />
</svelte:head>

<section class="band deep">
	<div class="in">
		<h1>{m.home_title()}</h1>
		<p>{m.home_intro()}</p>
	</div>
</section>
<section class="band">
	<div class="in">
		<h2>{m.countries()}</h2>
		<ul>
			{#each data.countries as country (country.slug)}
				<li>
					<h3><a href={localizeHref(`/countries/${country.slug}`)}>{country.name}</a></h3>
					{#if country.headline}<p>{country.headline}</p>{/if}
				</li>
			{/each}
		</ul>
	</div>
</section>
<section class="band field">
	<div class="in">
		<h2>{m.compare()}</h2>
		<Compare countries={data.countries} />
	</div>
</section>

<style>
	h1 + p {
		margin-block-start: 16px;
		font-size: 19px;
	}
	li {
		padding-block: 14px;
		border-block-start: 1px solid var(--line);
	}
</style>

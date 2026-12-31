<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { length } from '#lib/learn.ts';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { CourseCard } from '#lib/types.ts';

	let { courses }: { courses: CourseCard[] } = $props();
</script>

<ul>
	{#each courses as course (course.key)}
		{const photo = $derived(course.photo)}
		<li>
			<a class="card" href={localizeHref(`/learn/${course.key}`)}>
				{#if photo}
					<img
						src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
						width={photo.width}
						height={photo.height}
						alt=""
						style:object-position={photo.focus}
					/>
				{/if}
				<div>
					<p class="eyebrow muted">{length(course)}</p>
					<h3>{course.title}</h3>
					<p>{course.summary}</p>
				</div>
			</a>
			{#if photo}<p class="credit muted">{photo.caption}. <PhotoCredit {photo} /></p>{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1.75rem 1.5rem;
	}
	li {
		display: flex;
		flex-direction: column;
	}
	a.card {
		flex: 1;
		overflow: hidden;
		color: var(--text);
	}
	a.card:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
		text-decoration: none;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 10;
		object-fit: cover;
		background: var(--surface-2);
	}
	div {
		padding: 1.25rem 1.35rem 1.4rem;
	}
	h3 {
		margin-block: 0.4rem;
		font-size: var(--fs-h2);
		line-height: 1.2;
	}
	.credit {
		padding-block-start: 0.4rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
</style>

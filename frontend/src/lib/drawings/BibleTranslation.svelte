<script lang="ts">
	// Eight scenes along a winding road, from an unwritten language to a finished Bible. The words
	// are on the page, so it is hidden from screen readers.
</script>

{#snippet person(
	x: number,
	y: number,
	top: string,
	skin: string,
	hair: string,
	size = 1,
	arms = false
)}
	<g transform="translate({x} {y}) scale({size})">
		{#if arms}
			<path d="M-11-24-20-50M11-24 20-50" stroke={skin} stroke-width="5" stroke-linecap="round" />
		{/if}
		<path d="M-16 0Q-17-30 0-31T16 0z" fill={top} />
		<circle cy="-41" r="10" fill={skin} />
		<path d="M-10-41Q-11-53 0-53T10-41Q6-47 0-47T-10-41z" fill={hair} />
	</g>
{/snippet}

{#snippet page(x: number, y: number, w: number, h: number, lines: number)}
	<rect {x} {y} width={w} height={h} rx="3" fill="#fffdf8" stroke="#c9b993" stroke-width="2" />
	{#each { length: lines }, i (i)}
		<path
			d="M{x + 8} {y + 13 + i * 10}h{w - (i % 3 === 2 ? 28 : 16)}"
			stroke="#b9ab8d"
			stroke-width="3"
		/>
	{/each}
{/snippet}

{#snippet book(x: number, y: number, size = 1)}
	<g transform="translate({x} {y}) scale({size})">
		<path d="M-52-28Q-24-38 0-26Q24-38 52-28V24Q24 14 0 26Q-24 14-52 24z" fill="#8a4b45" />
		<path d="M-46-31Q-22-40 0-28V20Q-22 9-46 18z" fill="#fffdf8" />
		<path d="M46-31Q22-40 0-28V20Q22 9 46 18z" fill="#f7efdd" />
		<path
			d="M-39-22q17-5 31 2M-39-12q17-5 31 2M-39-2q17-5 31 2M39-22q-17-5-31 2M39-12q-17-5-31 2M39-2q-17-5-31 2"
			stroke="#b9ab8d"
			stroke-width="2.5"
		/>
	</g>
{/snippet}

<svg viewBox="0 0 1000 620" aria-hidden="true" fill="none">
	<rect width="1000" height="620" fill="#f1e8d8" />
	<path d="M0 90Q200 40 460 80T1000 60V0H0z" fill="#e9eee6" />
	<path d="M0 620V560Q240 520 520 565T1000 540V620z" fill="#e3e8d6" />
	<!-- The road. -->
	{#each [{ c: '#d9c9a5', w: 34 }, { c: '#fbf6ea', w: 26 }] as { c, w } (c)}
		<path
			d="M130 172H870Q960 172 960 310T870 448H40"
			stroke={c}
			stroke-width={w}
			stroke-linecap="round"
		/>
	{/each}
	<path
		d="M130 172H870Q960 172 960 310T870 448H130"
		stroke="#b9a26c"
		stroke-width="3"
		stroke-dasharray="10 12"
	/>
	{#each [{ x: 130, y: 172, c: '#e5ecf3' }, { x: 377, y: 172, c: '#f3e7f0' }, { x: 623, y: 172, c: '#e3efe7' }, { x: 870, y: 172, c: '#f6ecd8' }, { x: 870, y: 448, c: '#e5ecf3' }, { x: 623, y: 448, c: '#f7e7e3' }, { x: 377, y: 448, c: '#ecebf7' }, { x: 130, y: 448, c: '#f6ecd8' }] as { x, y, c } (`${x} ${y}`)}
		<circle cx={x} cy={y} r="104" fill="#fbf6ea" />
		<circle cx={x} cy={y} r="97" fill={c} />
	{/each}

	<!-- 1. A map, and the first letters. -->
	<path
		d="M66 196l40-14 44 14 42-14v50l-42 14-44-14-40 14z"
		fill="#d9e2c8"
		stroke="#94a67c"
		stroke-width="2.5"
	/>
	<path d="M106 182v50M150 196v50" stroke="#94a67c" stroke-width="2" />
	<path d="M74 222q24-16 48 0t62-14" stroke="#7fa0bb" stroke-width="4" />
	<path d="M170 206q-13-15-13-24a13 13 0 0 1 26 0q0 9-13 24z" fill="#8a2f2a" />
	<circle cx="170" cy="182" r="5" fill="#fffdf8" />
	<path
		d="M72 96h92q10 0 10 10v42q0 10-10 10h-48l-16 16v-16H72q-10 0-10-10v-42q0-10 10-10z"
		fill="#fffdf8"
		stroke="#9fb0c2"
		stroke-width="2.5"
	/>
	<g font-family="var(--font-display)" font-size="34" font-weight="600" text-anchor="middle">
		<text x="85" y="139" fill="#3f3d9a">a</text>
		<text x="118" y="139" fill="#2c5a43">ŋ</text>
		<text x="151" y="139" fill="#7d5512">ɓ</text>
	</g>

	<!-- 2. An open Bible under a glass. -->
	{@render book(377, 184, 1.25)}
	<path d="M428 206l30 32" stroke="#6b5a45" stroke-width="11" stroke-linecap="round" />
	<circle
		cx="406"
		cy="182"
		r="31"
		fill="#dfeaf3"
		fill-opacity=".8"
		stroke="#6b5a45"
		stroke-width="6"
	/>
	<text
		x="406"
		y="195"
		font-family="Georgia, serif"
		font-size="36"
		text-anchor="middle"
		fill="#3f3d9a"
	>
		λ
	</text>

	<!-- 3. A translator at work, with the older texts beside the draft. -->
	{@render person(623, 206, '#5f7a94', '#8d5f3f', '#2f241b', 1.5)}
	<path d="M552 206h142v10H552z" fill="#a87d59" />
	<path d="M562 216v38M684 216v38" stroke="#a87d59" stroke-width="7" />
	<path d="M598 206l-8-40h66l-8 40z" fill="#54617a" />
	<circle cx="623" cy="186" r="4" fill="#c9d3df" />
	<path
		d="M664 206v-10h28v10zM667 196v-9h26v9zM662 187v-9h27v9z"
		fill="#8a4b45"
		stroke="#f4eee3"
		stroke-width="1.5"
	/>
	{@render page(556, 176, 26, 30, 2)}

	<!-- 4. Neighbours listen under a tree. -->
	<path d="M864 244q8-52 0-92h16q-8 40 2 92z" fill="#8c6b4a" />
	<path
		d="M806 146q-8-34 26-38q10-28 40-22q34-8 42 22q32 4 24 38q-6 20-32 14q-32 16-64 0q-30 6-36-14z"
		fill="#9db48c"
	/>
	{@render person(818, 246, '#a9756a', '#7a5136', '#e6dccb', 0.95)}
	{@render person(850, 252, '#6f8b76', '#8d5f3f', '#2f241b', 0.95)}
	{@render person(926, 246, '#8c7a9e', '#7a5136', '#2f241b', 1.05)}
	{@render book(921, 224, 0.33)}
	{@render person(884, 254, '#c2a878', '#8d5f3f', '#4a3626', 0.75)}
	<path
		d="M899 196q-8 6-8 14M890 188q-13 9-13 23"
		stroke="#7d5512"
		stroke-width="3"
		stroke-linecap="round"
	/>

	<!-- 5. Translator and consultant compare the texts. -->
	{@render person(826, 470, '#5f7a94', '#8d5f3f', '#2f241b', 1.45)}
	{@render person(914, 470, '#94866a', '#d1a57f', '#a59a8a', 1.45)}
	<path d="M790 470h160v10H790z" fill="#a87d59" />
	<path d="M802 480v36M938 480v36" stroke="#a87d59" stroke-width="7" />
	<path
		d="M826 470l8-26h30l-6 26zM878 470l-2-26h30l6 26z"
		fill="#fffdf8"
		stroke="#c9b993"
		stroke-width="2"
	/>
	<path d="M838 452h18M836 460h18M883 452h18M884 460h18" stroke="#b9ab8d" stroke-width="2.5" />
	<path
		d="M853 374h34q8 0 8 8v14q0 8-8 8h-9l-8 9-8-9h-9q-8 0-8-8v-14q0-8 8-8z"
		fill="#fffdf8"
		stroke="#9fb0c2"
		stroke-width="2.5"
	/>
	<path d="M861 389l7 7 12-14" stroke="#2c5a43" stroke-width="4" stroke-linecap="round" />

	<!-- 6. Round again: a page of corrections. -->
	<path
		d="M563 432a64 64 0 0 1 112-28M683 464a64 64 0 0 1-112 28"
		stroke="#b9786f"
		stroke-width="7"
		stroke-linecap="round"
	/>
	<path
		d="M680 384v26h-26M566 512v-26h26"
		stroke="#b9786f"
		stroke-width="7"
		stroke-linecap="round"
		stroke-linejoin="round"
	/>
	{@render page(588, 402, 70, 92, 8)}
	<path d="M594 434h34M596 465h28" stroke="#8a2f2a" stroke-width="3" />
	<path
		d="M632 432q8-10 16 0M630 467l5 6 11-13"
		stroke="#8a2f2a"
		stroke-width="3"
		stroke-linecap="round"
	/>
	<path d="M652 488l34-46 10 7-34 46-13 6z" fill="#e3bd6b" stroke="#7d5512" stroke-width="2" />

	<!-- 7. A printed book, a phone and a recording. -->
	<path d="M316 408h62q6 0 6 6v82h-62q-10 0-10-9v-73q0-6 4-6z" fill="#3e5f82" />
	<path d="M322 484h62v12h-62q-7 0-7-6t7-6z" fill="#fffdf8" />
	<path d="M348 424v36M336 436h24" stroke="#e3bd6b" stroke-width="5" />
	<rect x="396" y="400" width="50" height="92" rx="8" fill="#3b352e" />
	<rect x="401" y="409" width="40" height="70" rx="2" fill="#ecebf7" />
	<path d="M414 422l16 10-16 10z" fill="#3f3d9a" />
	<path d="M407 456h28M407 464h28M407 472h18" stroke="#8b89c0" stroke-width="3" />
	<path
		d="M456 424q12 20 0 42M466 416q18 28 0 58"
		stroke="#8b89c0"
		stroke-width="4"
		stroke-linecap="round"
	/>

	<!-- 8. The day the book arrives. -->
	<g stroke="#e0b45c" stroke-width="5" stroke-linecap="round">
		<path d="M130 362v14M84 376l8 12M176 376l-8 12M60 410l13 6M200 410l-13 6" />
	</g>
	{@render book(130, 414, 0.62)}
	{@render person(130, 492, '#6b3a5e', '#7a5136', '#2f241b', 1.15, true)}
	{@render person(76, 500, '#5f7a94', '#8d5f3f', '#2f241b', 1, true)}
	{@render person(184, 500, '#6f8b76', '#7a5136', '#e6dccb', 1, true)}
	{@render person(102, 516, '#c2a878', '#8d5f3f', '#4a3626', 0.85)}
	{@render person(158, 516, '#a9756a', '#7a5136', '#2f241b', 0.85)}
</svg>

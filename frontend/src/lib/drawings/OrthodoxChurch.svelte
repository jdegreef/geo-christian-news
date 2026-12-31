<script lang="ts">
	// An Orthodox church cut open along its length. The words are on the page, so it is hidden
	// from screen readers. Colours are the light theme's: the page puts it on `.paper`.
</script>

{#snippet person(x: number, y: number, robe: string, hair: string, scarf = false, size = 1)}
	<g transform="translate({x} {y}) scale({size})">
		<path d="M-15 0Q-17-52-7-60h14Q17-52 15 0z" fill={robe} />
		{#if scarf}
			<path d="M-10-62Q-13-86 0-87T10-62L12-52H-12z" fill={hair} />
			<circle cx="3" cy="-73" r="7" fill="#b98a63" />
		{:else}
			<circle cx="1" cy="-72" r="9" fill="#b98a63" />
			<path d="M-9-71Q-10-83 1-83T9-76Q0-78-3-72T-7-65z" fill={hair} />
		{/if}
	</g>
{/snippet}

{#snippet saint(x: number, y: number, robe: string, size = 1, child = false)}
	<g transform="translate({x} {y}) scale({size})">
		<circle cy="-13" r="10" fill="#e3bd6b" stroke="#a57726" stroke-width="1" />
		<path d="M-13 16Q-13-4 0-4T13 16z" fill={robe} />
		<circle cy="-12" r="5" fill="#c79a72" />
		{#if child}
			<circle cx="1" cy="4" r="5.5" fill="#e3bd6b" />
			<circle cx="1" cy="4" r="3" fill="#c79a72" />
			<path d="M-5 16Q-4 7 1 7T7 16z" fill="#f4eee3" />
		{/if}
	</g>
{/snippet}

{#snippet icon(x: number, y: number, robe: string, child = false)}
	<g transform="translate({x} {y})">
		<rect x="-19" y="-29" width="38" height="50" rx="2" fill="#a57726" />
		<rect x="-16" y="-26" width="32" height="44" fill="#f0dba9" />
		{@render saint(0, 1, robe, 1, child)}
	</g>
{/snippet}

{#snippet cross(x: number, y: number, size = 1)}
	<path
		transform="translate({x} {y}) scale({size})"
		d="M0 0v-34M-7-28H7M-12-21H12M-8-7 8-11"
		stroke="#a57726"
		stroke-width="3.5"
		stroke-linecap="round"
	/>
{/snippet}

{#snippet candle(x: number, y: number, tall = 14)}
	<path d="M{x} {y}v{-tall}" stroke="#f7eed7" stroke-width="3.5" />
	<path d="M{x} {y - tall - 9}q4 5 0 9q-4-4 0-9z" fill="#e8a13d" />
{/snippet}

<svg viewBox="0 0 1000 620" aria-hidden="true" fill="none">
	<defs>
		<linearGradient id="oc-sky" x1="0" y1="0" x2="0" y2="1">
			<stop stop-color="#dfe7ee" />
			<stop offset="1" stop-color="#faf6ef" />
		</linearGradient>
		<radialGradient id="oc-gold">
			<stop stop-color="#f6e3b0" />
			<stop offset="1" stop-color="#dfbb70" />
		</radialGradient>
		<linearGradient id="oc-dome" x1="0" y1="0" x2="1" y2="0">
			<stop stop-color="#7d97ad" />
			<stop offset="1" stop-color="#55708a" />
		</linearGradient>
	</defs>
	<rect width="1000" height="620" fill="url(#oc-sky)" />
	<path d="M0 556Q170 520 330 548T700 540T1000 552V620H0z" fill="#d5dcc4" />
	<g fill="#a9b893">
		<path d="M38 556Q22 470 42 420Q62 470 48 556zM968 556Q950 462 972 404Q994 462 980 556z" />
	</g>

	<!-- The dome: its shell, then the inside. -->
	<path d="M344 214Q344 76 480 62Q616 76 616 214z" fill="url(#oc-dome)" />
	<path d="M362 214Q362 94 480 82Q598 94 598 214z" fill="url(#oc-gold)" />
	{@render cross(480, 62)}
	<circle cx="480" cy="152" r="50" fill="#5f7f9c" stroke="#a57726" stroke-width="3" />
	<circle cx="480" cy="138" r="24" fill="#e3bd6b" />
	<path d="M480 114v48M456 138h48" stroke="#a57726" stroke-width="2" />
	<path d="M445 187Q447 156 480 156T515 187Q500 202 480 202T445 187z" fill="#8a2f2a" />
	<path d="M480 157q22 1 32 24q-14 15-32 20z" fill="#3e5f82" />
	<path d="M467 139Q466 121 480 121T493 139Q492 158 480 162T467 139z" fill="#5b3f2a" />
	<ellipse cx="480" cy="139" rx="9" ry="12" fill="#c79a72" />
	<path d="M472 145q8 6 16 0q0 13-8 16q-8-3-8-16z" fill="#5b3f2a" />
	<rect x="494" y="172" width="15" height="19" rx="1.5" fill="#e3bd6b" stroke="#a57726" />

	<!-- Walls and roofs, cut through. -->
	<path d="M344 214h272v64H344z" fill="#cdb991" />
	<path d="M362 214h236v64H362z" fill="#f1e6cd" />
	<g fill="#c9dbe6" stroke="#a89469" stroke-width="2">
		{#each [388, 436, 484, 532, 572] as x, i (x)}
			{#if i !== 2}<path d="M{x - 12} 270v-28q0-12 12-12t12 12v28z" />{/if}
		{/each}
		<path d="M472 270v-28q0-12 12-12t12 12v28z" />
	</g>
	<path d="M232 278h496v282H232z" fill="#cdb991" />
	<path d="M250 296h460v264H250z" fill="#f7efdd" />
	<path d="M362 270h236v30H362z" fill="#f1e6cd" />
	<path d="M224 278h138v-14H238zM598 264h124l14 14H598z" fill="#6c869d" />
	<path d="M86 356h146v204H86z" fill="#cdb991" />
	<path d="M104 374h146v186H104z" fill="#f4e9d2" />
	<path d="M72 356h164v-12L212 326H96z" fill="#6c869d" />
	<path d="M728 326h112q90 16 90 118v116H728z" fill="#cdb991" />
	<path d="M710 344h126q76 14 76 104v112H710z" fill="#f3dfae" />
	<path d="M728 326v-14h112q80 10 98 96l-12-6q-24-64-86-76z" fill="#6c869d" />

	<!-- Openings between the three parts. -->
	<path d="M86 560V456q0-26 18-30v134z" fill="#f4e9d2" />
	<path d="M232 560V452q0-34 18-40v148z" fill="#f7efdd" />
	<path d="M66 560h20v-14H66zM50 574h36v-14H50z" fill="#bba67c" />
	<path d="M50 560h880v16H50z" fill="#bba67c" />
	<path d="M104 552h808v8H104z" fill="#b98f6a" />
	<path d="M712 540h200v20H712z" fill="#a87d59" />

	<!-- The narthex: an icon, and candles in sand. -->
	{@render icon(138, 438, '#3e5f82', true)}
	<path d="M190 552v-44M176 552h28" stroke="#a57726" stroke-width="5" />
	<path d="M168 496h44l-5 13h-34z" fill="#c79a45" />
	{#each [175, 183, 191, 199, 206] as x, i (x)}{@render candle(x, 496, 10 + (i % 3) * 4)}{/each}
	{@render person(140, 552, '#7a8f78', '#e6dccb', true, 1.05)}

	<!-- The nave: wall icons, windows, a hanging lamp and the people. -->
	<g fill="#d3e2ea" stroke="#a89469" stroke-width="2.5">
		<path d="M284 386v-46q0-17 17-17t17 17v46zM352 386v-46q0-17 17-17t17 17v46z" />
	</g>
	{@render icon(301, 432, '#8a2f2a')}
	{@render icon(369, 432, '#2c5a43')}
	{@render icon(566, 366, '#6b3a5e')}
	{@render icon(566, 432, '#3e5f82')}
	<path d="M480 202v158" stroke="#a57726" stroke-width="2" />
	<path d="M438 372h84M438 372l42-24 42 24" stroke="#a57726" stroke-width="3" />
	<path d="M432 374q48 22 96 0" stroke="#c79a45" stroke-width="5" />
	{#each [440, 460, 480, 500, 520] as x (x)}{@render candle(x, 372, 9)}{/each}
	{@render person(296, 552, '#8c7a9e', '#d8c7a8', true)}
	{@render person(338, 554, '#5f7a94', '#4a3626')}
	{@render person(372, 551, '#c2a878', '#8a4b45', true, 0.72)}
	{@render person(414, 553, '#6f8b76', '#8a8073')}
	{@render person(458, 554, '#a9756a', '#efe6d6', true)}
	{@render person(502, 552, '#54617a', '#2f241b')}
	{@render person(546, 554, '#94866a', '#5f7a94', true)}

	<!-- The icon screen, turned a little towards us. -->
	<path d="M604 556V398h132v158z" fill="#a57726" />
	<path d="M598 398h144v-13H598zM612 385h116v-12H612z" fill="#8c6420" />
	{@render cross(670, 373, 0.9)}
	<path d="M611 550v-94h36v94zM693 550v-94h36v94z" fill="#f0dba9" />
	{@render saint(629, 496, '#8a2f2a', 1.35, true)}
	{@render saint(711, 496, '#3e5f82', 1.35)}
	<path d="M652 556v-76q0-24 18-24t18 24v76z" fill="#f6e3b0" />
	<path d="M652 556v-54q9-2 17-12v66zM688 556v-54q-9-2-17-12v66z" fill="#c79a45" />
	{#each [661, 679] as x (x)}
		{#each [519, 541] as y (y)}<circle cx={x} cy={y} r="5.5" fill="#f0dba9" />{/each}
	{/each}
	{#each [618, 640, 670, 700, 722] as x, i (x)}
		<path d="M{x - 9} 448v-26q0-10 9-10t9 10v26z" fill="#f0dba9" />
		<g transform="translate({x} 438) scale(.6)">
			{@render saint(0, 0, ['#2c5a43', '#6b3a5e', '#8a2f2a', '#38557a', '#7d5512'][i])}
		</g>
	{/each}

	<!-- Beyond the screen: Mary above, the altar table, and the smaller table. -->
	<path d="M786 352h48q48 9 60 66q-54 30-108 8z" fill="#5f7f9c" />
	{@render saint(834, 398, '#8a2f2a', 1.6, true)}
	<path d="M752 540v-34h36v34z" fill="#8a9e8b" />
	<path d="M748 502h44v7h-44z" fill="#f4eee3" />
	<path d="M762 502v-3l-5-11h14l-5 11v3zM774 502q0-5 7-5t7 5z" fill="#c79a45" />
	<path
		d="M872 540v-62M846 478q0 20 26 20t26-20M856 476q0 13 16 13t16-13"
		stroke="#c79a45"
		stroke-width="3"
	/>
	{#each [846, 856, 872, 888, 898] as x (x)}{@render candle(x, 478, 7)}{/each}
	<path d="M808 540v-46h62v46z" fill="#9a4a44" />
	<path d="M802 488h74v9h-74z" fill="#f4eee3" />
	<path d="M839 501v26M830 510h18" stroke="#e3bd6b" stroke-width="3.5" />
	<path d="M814 488v-13h20v13z" fill="#e3bd6b" stroke="#a57726" stroke-width="1.5" />
	<path d="M846 488v-14l9-8 9 8v14z" fill="#c79a45" />
	<path d="M855 466v-9M851 461h8" stroke="#a57726" stroke-width="2" />
</svg>

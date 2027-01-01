import { dayName } from '#lib/dates.svelte.ts';
import { m } from '#lib/paraglide/messages.js';
import { localizeHref } from '#lib/paraglide/runtime.js';
import { SITE_HOST } from '#lib/site.ts';
import type { DayOfPrayer } from '#lib/types.ts';
import { EYEBROW, INNER, MARGIN, SMALL, creditRuns, photoPart, rect, text } from './pack.ts';
import { HEIGHT, INK, WIDTH, type Slide } from './slide.ts';

/** Slides for the Day of Prayer: a title, one prayer to a slide, and a last word to go out with. */
export function daySlides({ photo, week }: DayOfPrayer): Slide[] {
	const color = photo ? INK.onPhoto : INK.text;
	const title: Slide = {
		title: m.persecution_day_heading(),
		parts: [
			...(photo ? [photoPart(photo.folder, photo, { x: 0, y: 0, w: WIDTH, h: HEIGHT }, true)] : []),
			text({ x: MARGIN, y: 4.2, w: INNER, h: 1.4 }, m.persecution_day_heading(), {
				...{ size: 60, font: 'display', bold: true, color, valign: 'bottom' }
			}),
			text({ x: MARGIN, y: 5.75, w: INNER, h: 0.7 }, m.persecution_lead(), {
				...{ size: 24, font: 'sans', color }
			}),
			text(
				{ x: MARGIN, y: 6.8, w: INNER, h: 0.3 },
				[
					{ text: SITE_HOST, link: `https://${SITE_HOST}${localizeHref('/persecution')}` },
					...(photo ? [{ text: '  |  ' }, ...creditRuns(photo)] : [])
				],
				{ ...SMALL, color }
			)
		],
		notes: m.persecution_day_notes()
	};
	return [
		title,
		...week.map(({ title, text: words, read }, weekday): Slide => ({
			title,
			parts: [
				rect({ x: MARGIN, y: 0.9, w: 0.05, h: 5.4 }, INK.gold),
				text({ x: MARGIN + 0.5, y: 0.9, w: INNER - 1, h: 0.9 }, title, {
					...{ size: 38, font: 'display', bold: true, color: INK.text, valign: 'middle' }
				}),
				text({ x: MARGIN + 0.5, y: 1.95, w: INNER - 1, h: 4.35 }, words, {
					...{ size: 30, font: 'display', color: INK.text, valign: 'middle' }
				}),
				text(
					{ x: MARGIN + 0.5, y: 6.5, w: INNER - 1, h: 0.4 },
					m.persecution_read({ verse: read }),
					{ ...EYEBROW, size: 18 }
				)
			],
			notes: m.persecution_today({ day: dayName(weekday) })
		}))
	];
}

import { photoAsJpeg } from './canvas.ts';
import { HEIGHT, INK, OFFICE_FONT, WIDTH, fittedSize, type Slide } from './slide.ts';

const hex = (color: string) => color.slice(1);

/** The slides as a PowerPoint file with real, editable text and speaker notes. */
export async function slidesAsPowerPoint(title: string, slides: Slide[]): Promise<Blob> {
	// Large, so it is fetched only when someone asks for a file.
	const { default: PowerPoint } = await import('pptxgenjs');
	const deck = new PowerPoint();
	deck.defineLayout({ name: 'WIDE', width: WIDTH, height: HEIGHT });
	deck.layout = 'WIDE';
	deck.title = title;
	deck.author = 'Church Observer';
	deck.company = 'Church Observer';
	deck.theme = { headFontFace: OFFICE_FONT.display, bodyFontFace: OFFICE_FONT.sans };
	const measure = document.createElement('canvas').getContext('2d')!;

	for (const slide of slides) {
		const page = deck.addSlide();
		page.background = { color: hex(INK.paper) };
		for (const part of slide.parts) {
			const { x, y, w, h } = part;
			if (part.kind === 'photo') {
				page.addImage({ data: await photoAsJpeg(part), altText: part.alt, x, y, w, h });
			} else if (part.kind === 'rect') {
				page.addShape('rect', { x, y, w, h, fill: { color: hex(part.fill) } });
			} else if (part.kind === 'text') {
				const color = hex(part.color);
				page.addText(
					part.runs.map(({ text, link }) => ({
						text,
						options: link ? { hyperlink: { url: link }, color } : {}
					})),
					{
						x,
						y,
						w,
						h,
						color,
						fontFace: OFFICE_FONT[part.font],
						fontSize: fittedSize(measure, part),
						bold: part.bold,
						align: part.align ?? 'left',
						valign: part.valign ?? 'top',
						margin: 0
					}
				);
			}
		}
		page.addNotes(slide.notes);
	}
	return (await deck.write({ outputType: 'blob' })) as Blob;
}

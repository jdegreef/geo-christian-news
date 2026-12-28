import { api } from '#lib/server/api.ts';

const cell = (value: string | number) => {
	const text = String(value);
	return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
};

export const GET = async ({ fetch, params }) => {
	const rows = await api<(string | number)[][]>(fetch, `downloads/${params.key}/`);
	const lines = rows.map((row) => row.map(cell).join(',')).join('\r\n');
	// The mark at the start tells Excel that the letters are UTF-8.
	return new Response(`\uFEFF${lines}\r\n`, {
		headers: {
			'Content-Type': 'text/csv; charset=utf-8',
			'Content-Disposition': `attachment; filename="church-observer-${params.key}.csv"`,
			'X-Robots-Tag': 'noindex'
		}
	});
};

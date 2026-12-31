import { api } from '#lib/server/api.ts';
import { csv } from '#lib/server/csv.ts';

export const GET = async ({ fetch, params }) =>
	csv(params.key, await api<(string | number)[][]>(fetch, `downloads/${params.key}/`));

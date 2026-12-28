import { api } from '#lib/server/api.ts';
import type { GuideCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	guides: (await api<GuideCard[]>(fetch, 'guides/')).filter((g) => g.kind === 'headline')
});

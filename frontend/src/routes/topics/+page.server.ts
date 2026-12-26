import { api } from '#lib/server/api.ts';
import type { TopicCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({ topics: await api<TopicCard[]>(fetch, 'topics/') });

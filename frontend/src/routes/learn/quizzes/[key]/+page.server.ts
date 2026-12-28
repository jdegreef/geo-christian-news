import { api } from '#lib/server/api.ts';
import type { Learn, Question, Titled } from '#lib/types.ts';

type Quiz = Titled & { summary: string; questions: Question[] };

export const load = async ({ fetch, params }) => {
	const [quiz, { quizzes }] = await Promise.all([
		api<Quiz>(fetch, `learn/quizzes/${encodeURIComponent(params.key)}/`),
		api<Learn>(fetch, 'learn/')
	]);
	return { quiz, others: quizzes.filter((q) => q.key !== quiz.key) };
};

import { onMount } from 'svelte';

/** The steps of each course a reader has done. They stay on this device and are never sent anywhere. */
const KEY = 'courses-done';

function read(): Record<string, number[]> {
	try {
		const saved = JSON.parse(localStorage.getItem(KEY) ?? '{}');
		return saved && typeof saved === 'object' ? saved : {};
	} catch {
		return {};
	}
}

/** How many steps of each course are done, for a page about all of them. */
export function everyCourse() {
	let all = $state<Record<string, number[]>>({});
	onMount(() => (all = read()));
	return { done: (key: string) => (Array.isArray(all[key]) ? all[key].length : 0) };
}

/** `ready` is false until the page is in a browser, which alone knows what is done. */
export function progress(course: () => string) {
	let all = $state<Record<string, number[]>>({});
	let ready = $state(false);
	onMount(() => {
		all = read();
		ready = true;
	});
	const saved = $derived(all[course()]);
	const done = $derived(Array.isArray(saved) ? saved : []);
	return {
		get ready() {
			return ready;
		},
		get done() {
			return done;
		},
		toggle(step: number) {
			const now = done.includes(step) ? done.filter((n) => n !== step) : [...done, step];
			// Read again, in case another tab has saved something since.
			all = { ...read(), [course()]: now };
			try {
				localStorage.setItem(KEY, JSON.stringify(all));
			} catch {
				// Storage is full or switched off: the course works without it.
			}
		}
	};
}

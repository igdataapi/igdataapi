import { describe, expect, it, vi } from 'vitest';

import { Igdataapi } from '../nodes/Igdataapi/Igdataapi.node';
import {
	MAX_POSTS,
	MAX_USERS,
	MAX_USERS_POSTS,
	OPERATIONS,
	cleanShortcode,
	cleanShortcodes,
	cleanUsername,
	cleanUsernames,
	findOperation,
} from '../nodes/Igdataapi/operations';

type Body = Record<string, unknown>;

/** The tools of the hosted MCP server (docs/03-architecture.md section 8). */
const MCP_TOOLS = [
	'get_user',
	'get_users',
	'get_user_posts',
	'get_users_posts',
	'get_post',
	'get_posts',
	'get_post_comments',
	'get_balance',
];

const CODE = 'DAbc123xyz_';
const CODE2 = 'C9-zY8xW7vU';

/** A stand-in for the n8n execution context, with a scripted sequence of responses. */
function context(params: Record<string, unknown>, responses: Body[], opts: { items?: number; continueOnFail?: boolean } = {}) {
	const requests: Array<Record<string, unknown>> = [];
	let call = 0;
	const ctx = {
		getInputData: () => Array.from({ length: opts.items ?? 1 }, () => ({ json: {} })),
		getNodeParameter: (name: string, _i: number, fallback?: unknown) =>
			name in params ? params[name] : fallback,
		continueOnFail: () => opts.continueOnFail ?? false,
		getNode: () => ({ name: 'igdataapi', type: 'igdataapi' }),
		helpers: {
			httpRequestWithAuthentication: vi.fn(async function (this: unknown, cred: string, request: Record<string, unknown>) {
				expect(cred).toBe('igdataapiApi');
				requests.push(request);
				const next = responses[Math.min(call, responses.length - 1)];
				call += 1;
				if (next instanceof Error) throw next;
				return next;
			}),
		},
	};
	return { ctx, requests };
}

const run = async (ctx: unknown) => (await Igdataapi.prototype.execute.call(ctx as never))[0];

describe('usernames and shortcodes', () => {
	it('strips the at sign and the spaces from a username, and lower-cases it', () => {
		expect(cleanUsername('  @NatGeo ')).toBe('natgeo');
		expect(cleanUsername('nasa.goddard_')).toBe('nasa.goddard_');
		expect(cleanUsername('a'.repeat(30))).toBe('a'.repeat(30));
	});

	it('refuses what cannot be an Instagram username', () => {
		for (const bad of ['', '@', ' ', 'a'.repeat(31), 'nat geo', 'nat/geo', '../me', 'natgeo?x=1', 'nätgeo', '@@natgeo']) {
			expect(() => cleanUsername(bad)).toThrow(/not an Instagram username/);
		}
	});

	it('keeps a shortcode as it is, case and all', () => {
		expect(cleanShortcode(` ${CODE} `)).toBe(CODE);
		expect(cleanShortcode(CODE2)).toBe(CODE2);
		expect(cleanShortcode('abcde')).toBe('abcde');
	});

	it('takes the shortcode out of the address of a post, a reel or a video', () => {
		for (const url of [
			`https://www.instagram.com/p/${CODE}/`,
			`https://www.instagram.com/p/${CODE}`,
			`https://instagram.com/reel/${CODE}/`,
			`https://www.instagram.com/reels/${CODE}/`,
			`https://www.instagram.com/tv/${CODE}/`,
			`http://m.instagram.com/p/${CODE}/`,
			`www.instagram.com/p/${CODE}/`,
			`https://www.instagram.com/natgeo/p/${CODE}/`,
			`https://www.instagram.com/natgeo/reel/${CODE}/`,
			`https://www.instagram.com/p/${CODE}/?img_index=2&igsh=abc`,
			`https://www.instagram.com/p/${CODE}/#comments`,
			`HTTPS://WWW.INSTAGRAM.COM/P/${CODE}/`,
		]) {
			expect(cleanShortcode(url)).toBe(CODE);
		}
	});

	it('refuses what is neither a shortcode nor the address of a post', () => {
		for (const bad of [
			'',
			'abcd',
			'a'.repeat(65),
			'../me',
			'abc/../def',
			'https://www.instagram.com/natgeo/',
			'https://www.instagram.com/stories/natgeo/123/',
			`https://www.instagram.com.evil.example/p/${CODE}/`,
			`https://evil.example/p/${CODE}/`,
			`https://www.instagram.com/p/${CODE}/extra/`,
		]) {
			expect(() => cleanShortcode(bad)).toThrow(/not a post/);
		}
	});

	it('folds a messy list into one comma separated string and checks its size', () => {
		expect(cleanUsernames('@NatGeo, nasa ,, instagram ', MAX_USERS)).toBe('natgeo,nasa,instagram');
		expect(cleanShortcodes(` ${CODE}, https://www.instagram.com/reel/${CODE2}/ ,`, MAX_POSTS)).toBe(`${CODE},${CODE2}`);
		expect(() => cleanUsernames(' , ', MAX_USERS)).toThrow(/at least one/);
		expect(() => cleanUsernames(Array.from({ length: 21 }, (_, n) => `u${n}`).join(','), MAX_USERS_POSTS)).toThrow(/At most 20/);
		expect(() => cleanShortcodes(Array.from({ length: 101 }, (_, n) => `code${n}x`).join(','), MAX_POSTS)).toThrow(/At most 100/);
		expect(() => cleanUsernames('natgeo,nat geo', MAX_USERS)).toThrow(/not an Instagram username/);
	});
});

describe('the operation table', () => {
	it('refuses an operation that does not exist', () => {
		expect(() => findOperation('user', 'delete')).toThrow(/Unknown operation/);
		expect(() => findOperation('post', 'getUser')).toThrow(/Unknown operation/);
		expect(() => findOperation('video', 'getVideo')).toThrow(/Unknown operation/);
	});

	it('says what every operation costs, so the cost shows while building a flow', () => {
		for (const spec of Object.values(OPERATIONS).flat()) {
			expect(spec.credits.toLowerCase()).toMatch(/20 credits|free/);
		}
	});

	it('offers every MCP tool, with the same name, and nothing else', () => {
		const snake = Object.values(OPERATIONS)
			.flat()
			.map((spec) => spec.name.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`));
		expect(snake.sort()).toEqual([...MCP_TOOLS].sort());
	});

	it('has only the routes of the API', () => {
		const paths = Object.values(OPERATIONS)
			.flat()
			.map((spec) => spec.path({ username: 'natgeo', shortcode: CODE }));
		expect(paths.sort()).toEqual(
			[
				'/v1/me',
				'/v1/posts/batch',
				`/v1/posts/${CODE}`,
				`/v1/posts/${CODE}/comments`,
				'/v1/users/@natgeo',
				'/v1/users/@natgeo/posts',
				'/v1/users/batch',
				'/v1/users/posts/batch',
			].sort(),
		);
	});
});

describe('reading one object', () => {
	it('unwraps data and returns a single item, with the @ in the path', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUser', username: '@NatGeo' },
			[{ data: { username: 'natgeo', followers: 12 }, credits_charged: 20 }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/users/@natgeo');
		expect(requests[0].method).toBe('GET');
		expect(requests[0].baseURL).toBe('https://api.igdataapi.com');
		expect(requests[0].qs).toEqual({});
		expect(out).toHaveLength(1);
		expect(out[0].json).toEqual({ username: 'natgeo', followers: 12 });
	});

	it('keeps an account named batch or posts off the batch routes', async () => {
		for (const name of ['batch', 'posts']) {
			const one = context({ resource: 'user', operation: 'getUser', username: name }, [{ data: {} }]);
			await run(one.ctx);
			expect(one.requests[0].url).toBe(`/v1/users/@${name}`);
			const posts = context({ resource: 'user', operation: 'getUserPosts', username: name }, [{ data: [] }]);
			await run(posts.ctx);
			expect(posts.requests[0].url).toBe(`/v1/users/@${name}/posts`);
		}
	});

	it('reads a post by shortcode or by address', async () => {
		const byCode = context({ resource: 'post', operation: 'getPost', shortcode: ` ${CODE} ` }, [
			{ data: { shortcode: CODE, likes: 10 }, credits_charged: 20 },
		]);
		const out = await run(byCode.ctx);
		expect(byCode.requests[0].url).toBe(`/v1/posts/${CODE}`);
		expect(out[0].json).toEqual({ shortcode: CODE, likes: 10 });

		const byUrl = context(
			{ resource: 'post', operation: 'getPost', shortcode: `https://www.instagram.com/reel/${CODE}/?igsh=x` },
			[{ data: { shortcode: CODE } }],
		);
		await run(byUrl.ctx);
		expect(byUrl.requests[0].url).toBe(`/v1/posts/${CODE}`);
	});

	it('gives one item per comment of a post, with no cursor and no paging', async () => {
		const { ctx, requests } = context(
			{ resource: 'post', operation: 'getPostComments', shortcode: `https://www.instagram.com/p/${CODE}/` },
			[{ data: [{ id: '1', text: 'wow' }, { id: '2', text: 'nice' }], next_cursor: 'never' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe(`/v1/posts/${CODE}/comments`);
		expect(requests[0].qs).toEqual({});
		expect(out.map((item) => (item.json as Body).id)).toEqual(['1', '2']);
	});

	it('adds _meta only when asked', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'getUser', username: 'natgeo', options: { includeMetadata: true } },
			[{ data: { username: 'natgeo' }, credits_charged: 20, balance_remaining: 980, cache: 'miss' }],
		);
		const out = await run(ctx);
		expect((out[0].json as Body)._meta).toMatchObject({ credits_charged: 20, balance_remaining: 980 });
	});

	it('reads the balance with no query at all', async () => {
		const { ctx, requests } = context({ resource: 'account', operation: 'getBalance' }, [
			{ balance: 980, rate_limit_qps: 5 },
		]);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/me');
		expect(requests[0].qs).toEqual({});
		expect(out[0].json).toMatchObject({ balance: 980 });
	});

	it('leaves fresh out unless the option is on, and sends it when it is', async () => {
		const off = context({ resource: 'post', operation: 'getPost', shortcode: CODE }, [{ data: {} }]);
		await run(off.ctx);
		expect(off.requests[0].qs).not.toHaveProperty('fresh');
		const on = context({ resource: 'post', operation: 'getPost', shortcode: CODE, options: { fresh: true } }, [
			{ data: {} },
		]);
		await run(on.ctx);
		expect(on.requests[0].qs).toEqual({ fresh: true });
	});
});

describe('the posts of an account', () => {
	it('reads one page and sends no count, because a page costs the same whatever its size', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserPosts', username: 'natgeo' },
			[{ data: Array.from({ length: 12 }, (_, n) => ({ shortcode: `code${n}x` })) }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/users/@natgeo/posts');
		expect(requests[0].qs).toEqual({});
		expect(out).toHaveLength(12);
	});

	it('trims the page to the limit and asks for no next page', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserPosts', username: 'natgeo', limit: 3 },
			[{ data: [{ id: '1' }, { id: '2' }, { id: '3' }, { id: '4' }], next_cursor: 'c1' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(out).toHaveLength(3);
	});

	it('asks for a next page only when the first did not fill the limit', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserPosts', username: 'natgeo', limit: 4 },
			[
				{ data: [{ id: '1' }, { id: '2' }], next_cursor: 'c1' },
				{ data: [{ id: '3' }, { id: '4' }, { id: '5' }], next_cursor: 'c2' },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(2);
		expect(requests[1].qs).toEqual({ cursor: 'c1' });
		expect(out.map((item) => (item.json as Body).id)).toEqual(['1', '2', '3', '4']);
	});

	it('follows the cursor to the end when Return All is on', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserPosts', username: 'natgeo', returnAll: true, options: { fresh: true } },
			[
				{ data: [{ id: '1' }], next_cursor: 'c1' },
				{ data: [{ id: '2' }], next_cursor: 'c2' },
				{ data: [{ id: '3' }] },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(3);
		expect(requests[0].qs).toEqual({ fresh: true });
		expect(requests[2].qs).toEqual({ fresh: true, cursor: 'c2' });
		expect(out.map((item) => (item.json as Body).id)).toEqual(['1', '2', '3']);
	});

	it('stops at Max Pages even when the cursor keeps going', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserPosts', username: 'natgeo', returnAll: true, options: { maxPages: 2 } },
			[{ data: [{ id: '1' }], next_cursor: 'always' }],
		);
		await run(ctx);
		expect(requests).toHaveLength(2);
	});

	it('stops on an empty page even when a cursor comes back', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserPosts', username: 'natgeo', returnAll: true },
			[{ data: [], next_cursor: 'c1' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(out).toHaveLength(0);
	});

	it('never pages a single read', async () => {
		const { ctx, requests } = context({ resource: 'post', operation: 'getPost', shortcode: CODE }, [
			{ data: { shortcode: CODE }, next_cursor: 'c1' },
		]);
		await run(ctx);
		expect(requests).toHaveLength(1);
	});
});

describe('batches', () => {
	it('folds a comma separated list of usernames into one request', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUsers', usernames: '@NatGeo, nasa ,instagram' },
			[{ data: [{ username: 'natgeo' }] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/batch');
		expect(requests[0].qs).toEqual({ usernames: 'natgeo,nasa,instagram' });
	});

	it('gets the newest posts of many accounts, one item per account', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUsersPosts', usernames: '@natgeo, nasa' },
			[
				{
					data: [
						{ username: 'natgeo', posts: [{ id: '1' }, { id: '2' }] },
						{ username: 'nasa', posts: [] },
					],
				},
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/users/posts/batch');
		expect(requests[0].qs).toEqual({ usernames: 'natgeo,nasa' });
		expect(out.map((o) => (o.json as Body).username)).toEqual(['natgeo', 'nasa']);
	});

	it('sends a batch of posts as shortcodes, addresses turned into shortcodes', async () => {
		const { ctx, requests } = context(
			{ resource: 'post', operation: 'getPosts', shortcodes: `${CODE}, https://www.instagram.com/reel/${CODE2}/ ,` },
			[{ data: [{ shortcode: CODE }, { shortcode: CODE2 }] }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/posts/batch');
		expect(requests[0].qs).toEqual({ shortcodes: `${CODE},${CODE2}` });
		expect(out).toHaveLength(2);
	});

	it('refuses a batch that is too large before any request', async () => {
		const big = context(
			{ resource: 'user', operation: 'getUsersPosts', usernames: Array.from({ length: 21 }, (_, n) => `u${n}`).join(',') },
			[{ data: [] }],
		);
		await expect(run(big.ctx)).rejects.toThrow();
		expect(big.requests).toHaveLength(0);
		const many = context(
			{ resource: 'user', operation: 'getUsers', usernames: Array.from({ length: 100 }, (_, n) => `u${n}`).join(',') },
			[{ data: [] }],
		);
		await run(many.ctx);
		expect(many.requests).toHaveLength(1);
	});

	it('reports the inputs a batch skipped, with the metadata option on', async () => {
		const { ctx } = context(
			{ resource: 'post', operation: 'getPosts', shortcodes: `${CODE},${CODE2}`, options: { includeMetadata: true } },
			[{ data: [{ shortcode: CODE }], errors: [{ input: CODE2, code: 'not_found', reason: 'unavailable' }] }],
		);
		const out = await run(ctx);
		expect((out[1].json as Body)._errors).toEqual([{ input: CODE2, code: 'not_found', reason: 'unavailable' }]);
	});
});

describe('path safety', () => {
	it('sends no request for a username or a shortcode that could leave its path segment', async () => {
		for (const [operation, field, value] of [
			['getUser', 'username', '../me'],
			['getUserPosts', 'username', 'a/b'],
			['getUser', 'username', ''],
		] as const) {
			const { ctx, requests } = context({ resource: 'user', operation, [field]: value }, [{ data: [] }]);
			await expect(run(ctx)).rejects.toThrow();
			expect(requests).toHaveLength(0);
		}
		for (const value of ['..', `${CODE}/../me`, '', 'https://evil.example/p/abcdef/']) {
			const { ctx, requests } = context({ resource: 'post', operation: 'getPostComments', shortcode: value }, [{ data: [] }]);
			await expect(run(ctx)).rejects.toThrow();
			expect(requests).toHaveLength(0);
		}
	});

	it('keeps a username of only dots inside its segment, behind the @', async () => {
		const { ctx, requests } = context({ resource: 'user', operation: 'getUser', username: '..' }, [{ data: {} }]);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/@..');
	});
});

describe('failures', () => {
	it('carries on with an error item when the node is set to continue', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'getUser', username: 'natgeo' },
			[new Error('balance is zero') as never],
			{ continueOnFail: true },
		);
		const out = await run(ctx);
		expect(out[0].json).toMatchObject({ error: 'balance is zero' });
	});

	it('gives a bad username as an error item too, when the node is set to continue', async () => {
		const { ctx, requests } = context({ resource: 'user', operation: 'getUser', username: 'nat geo' }, [{ data: {} }], {
			continueOnFail: true,
		});
		const out = await run(ctx);
		expect((out[0].json as Body).error).toMatch(/not an Instagram username/);
		expect(requests).toHaveLength(0);
	});

	it('throws otherwise', async () => {
		const { ctx } = context({ resource: 'user', operation: 'getUser', username: 'natgeo' }, [
			new Error('balance is zero') as never,
		]);
		await expect(run(ctx)).rejects.toThrow();
	});

	it('keeps one output item per input item', async () => {
		const { ctx } = context({ resource: 'user', operation: 'getUser', username: 'natgeo' }, [{ data: { username: 'natgeo' } }], {
			items: 3,
		});
		const out = await run(ctx);
		expect(out).toHaveLength(3);
		expect(out.map((item) => item.pairedItem)).toEqual([{ item: 0 }, { item: 1 }, { item: 2 }]);
	});
});

describe('the node description', () => {
	const description = new Igdataapi().description;

	it('names every resource of the operation table', () => {
		const resource = description.properties.find((p) => p.name === 'resource');
		const values = (resource?.options ?? []).map((o) => (o as { value: string }).value);
		expect(values.sort()).toEqual(Object.keys(OPERATIONS).sort());
	});

	it('shows the paging fields for the posts of an account and for nothing else', () => {
		const returnAll = description.properties.find((p) => p.name === 'returnAll');
		expect(returnAll?.displayOptions?.show?.operation).toEqual(['getUserPosts']);
		const limits = description.properties.filter((p) => p.name === 'limit');
		expect(limits).toHaveLength(1);
		expect(limits[0].displayOptions?.show?.operation).toEqual(['getUserPosts']);
	});

	it('gives each batch its own limit in the field hint', () => {
		const usernames = description.properties.filter((p) => p.name === 'usernames');
		const hint = (op: string) =>
			usernames.find((p) => ((p.displayOptions?.show?.operation ?? []) as string[]).includes(op))?.description;
		expect(hint('getUsers')).toMatch(/100/);
		expect(hint('getUsersPosts')).toMatch(/20/);
	});

	it('uses the igdataapi credential and icons', () => {
		expect(description.credentials).toEqual([{ name: 'igdataapiApi', required: true }]);
		expect(description.icon).toEqual({ light: 'file:igdataapi.svg', dark: 'file:igdataapi.dark.svg' });
	});
});

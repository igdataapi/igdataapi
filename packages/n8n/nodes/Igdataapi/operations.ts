/**
 * One table for every read the node can do.
 *
 * Kept free of n8n imports so it can be unit tested on its own, and so the node
 * file stays a thin loop over this table.
 *
 * The operation values are the names of the tools of the hosted MCP server, in
 * camel case: `getUserPosts` is the MCP tool `get_user_posts`. The LangChain
 * toolkit and the LlamaIndex tool spec use the same names.
 */

export type Resource = 'user' | 'post' | 'account';

export interface OperationSpec {
	/** Value stored in the `operation` parameter: the MCP tool name in camel case. */
	name: string;
	/** Label in the node's operation dropdown. */
	displayName: string;
	/** What the dropdown says under the label. */
	description: string;
	/** Sentence for the node creator panel, such as "Get a profile". */
	action: string;
	/** REST path. Every value in it is already checked and url-safe. */
	path: (p: Params) => string;
	/** Fixed query parameters built from the node's own fields. */
	query?: (p: Params) => Record<string, string | number | boolean | undefined>;
	/** Reads a page at a time and answers `next_cursor`. */
	paged?: boolean;
	/** Where the entities sit in the response body. */
	collection: 'data' | 'single';
	/** Shown in the field hints, so the cost is visible while building a flow. */
	credits: string;
}

export interface Params {
	/** A username, with or without @. */
	username?: string;
	/** Usernames, comma separated, for the batches. */
	usernames?: string;
	/** A shortcode or the address of a post. */
	shortcode?: string;
	/** Shortcodes or post addresses, comma separated. */
	shortcodes?: string;
	cursor?: string;
	fresh?: boolean;
}

/** At most this many usernames in Get Many. */
export const MAX_USERS = 100;
/** At most this many accounts in Get Posts of Many. */
export const MAX_USERS_POSTS = 20;
/** At most this many posts in Get Many. */
export const MAX_POSTS = 100;

const USERNAME = /^[A-Za-z0-9._]{1,30}$/;
const SHORTCODE = /^[A-Za-z0-9_-]{5,64}$/;
/**
 * The address of a post: instagram.com, optional www. or m., an optional
 * /{username}/ before the kind, then /p/, /reel/, /reels/ or /tv/ and the
 * shortcode. A query string or a fragment after it is ignored.
 */
const POST_URL =
	/^(?:https?:\/\/)?(?:www\.|m\.)?instagram\.com\/(?:[A-Za-z0-9._]{1,30}\/)?(?:p|reels?|tv)\/([A-Za-z0-9_-]{5,64})\/?(?:[?#].*)?$/i;

/**
 * " @NatGeo " -> "natgeo". The API reads a username in any case, with or
 * without the @, and gives it in lower case.
 */
export function cleanUsername(value: string): string {
	const clean = String(value ?? '').trim().replace(/^@/, '');
	if (!USERNAME.test(clean)) {
		throw new Error(
			`"${String(value ?? '').trim()}" is not an Instagram username: 1 to 30 letters, digits, dots or underscores, with or without a leading @`,
		);
	}
	return clean.toLowerCase();
}

/**
 * A shortcode, or the address of a post, gives the shortcode. A shortcode is
 * case-sensitive, so the case stays as it is.
 *   "https://www.instagram.com/p/DAbc123xyz_/?img_index=1" -> "DAbc123xyz_"
 */
export function cleanShortcode(value: string): string {
	const clean = String(value ?? '').trim();
	if (SHORTCODE.test(clean)) return clean;
	const match = POST_URL.exec(clean);
	if (match) return match[1];
	throw new Error(
		`"${clean}" is not a post: give its shortcode (5 to 64 letters, digits, _ or -) or its address, such as https://www.instagram.com/p/SHORTCODE/`,
	);
}

/** Split a comma separated field, drop empty entries, and check the count. */
function list(value: string, clean: (entry: string) => string, max: number, what: string): string {
	const entries = String(value ?? '')
		.split(',')
		.map((entry) => entry.trim())
		.filter((entry) => entry.length > 0)
		.map(clean);
	if (entries.length === 0) throw new Error(`Give at least one ${what}`);
	if (entries.length > max) throw new Error(`At most ${max} ${what}s in one request, not ${entries.length}`);
	return entries.join(',');
}

/** "@NatGeo, nasa ,," -> "natgeo,nasa". */
export function cleanUsernames(value: string, max: number): string {
	return list(value, cleanUsername, max, 'username');
}

/** Shortcodes and post addresses -> shortcodes, comma separated. */
export function cleanShortcodes(value: string, max: number): string {
	return list(value, cleanShortcode, max, 'shortcode');
}

/**
 * The path of one account. The @ in front keeps an account named "batch" or
 * "posts" off the batch routes; the API takes it off again.
 */
const userPath = (p: Params) => `/v1/users/@${cleanUsername(p.username ?? '')}`;
const postPath = (p: Params) => `/v1/posts/${cleanShortcode(p.shortcode ?? '')}`;

export const OPERATIONS: Record<Resource, OperationSpec[]> = {
	user: [
		{
			name: 'getUser',
			displayName: 'Get',
			description:
				'Get the public profile of one account: name, bio, link, counts of followers, following and posts, private and verified state',
			action: 'Get a profile',
			path: userPath,
			collection: 'single',
			credits: '20 credits.',
		},
		{
			name: 'getUsers',
			displayName: 'Get Many',
			description: 'Get up to 100 profiles in one request, by username',
			action: 'Get many profiles',
			path: () => '/v1/users/batch',
			query: (p) => ({ usernames: cleanUsernames(p.usernames ?? '', MAX_USERS) }),
			collection: 'data',
			credits: '20 credits per profile found. Usernames that do not exist cost nothing.',
		},
		{
			name: 'getUserPosts',
			displayName: 'Get Posts',
			description:
				'Get the posts of an account, newest first, 12 a page. Pass next_cursor back as the cursor for the next page. A post here has no time, likes, comments count or location: use Get Post for them',
			action: 'Get the posts of an account',
			path: (p) => `${userPath(p)}/posts`,
			paged: true,
			collection: 'data',
			credits: '20 credits per page, whatever its size. An empty page is free; a private account is a not_found, free.',
		},
		{
			name: 'getUsersPosts',
			displayName: 'Get Posts of Many',
			description:
				'Get the newest posts of up to 20 accounts in one request, one item per account in input order',
			action: 'Get the posts of many accounts',
			path: () => '/v1/users/posts/batch',
			query: (p) => ({ usernames: cleanUsernames(p.usernames ?? '', MAX_USERS_POSTS) }),
			collection: 'data',
			credits:
				'20 credits per account with posts. An account with no posts, a private one or one that does not exist costs nothing.',
		},
	],
	post: [
		{
			name: 'getPost',
			displayName: 'Get',
			description:
				'Get one post (image, video, reel or carousel) by shortcode or address: caption, counts, owner, location and media',
			action: 'Get a post',
			path: postPath,
			collection: 'single',
			credits: '20 credits.',
		},
		{
			name: 'getPosts',
			displayName: 'Get Many',
			description: 'Get up to 100 posts in one request, by shortcode or address',
			action: 'Get many posts',
			path: () => '/v1/posts/batch',
			query: (p) => ({ shortcodes: cleanShortcodes(p.shortcodes ?? '', MAX_POSTS) }),
			collection: 'data',
			credits: '20 credits per post found. Missing, private and hidden posts cost nothing.',
		},
		{
			name: 'getPostComments',
			displayName: 'Get Comments (Beta)',
			description:
				'Get the 9-12 newest comments that the logged-out page of a post holds. Beta: no next page',
			action: 'Get the comments of a post',
			path: (p) => `${postPath(p)}/comments`,
			collection: 'data',
			credits: '20 credits per call. A post with no comments on its page is free.',
		},
	],
	account: [
		{
			name: 'getBalance',
			displayName: 'Get Balance',
			description: 'Get the credits left on the key and its rate limit',
			action: 'Get the balance',
			path: () => '/v1/me',
			collection: 'single',
			credits: 'Free.',
		},
	],
};

export function findOperation(resource: string, operation: string): OperationSpec {
	const found = OPERATIONS[resource as Resource]?.find((spec) => spec.name === operation);
	if (!found) throw new Error(`Unknown operation "${operation}" for resource "${resource}"`);
	return found;
}

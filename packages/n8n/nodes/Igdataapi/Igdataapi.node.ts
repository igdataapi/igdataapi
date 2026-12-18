import type {
	IDataObject,
	IExecuteFunctions,
	IHttpRequestOptions,
	INodeExecutionData,
	INodeType,
	INodeTypeDescription,
} from 'n8n-workflow';
import { NodeApiError, NodeOperationError } from 'n8n-workflow';

import { OPERATIONS, findOperation, type Params, type Resource } from './operations';

const BASE_URL = 'https://api.igdataapi.com';

const RESOURCES: Array<{ name: string; value: Resource }> = [
	{ name: 'User', value: 'user' },
	{ name: 'Post', value: 'post' },
	{ name: 'Account', value: 'account' },
];

/** Operations that page with a cursor, for displayOptions. */
const paged = Object.values(OPERATIONS)
	.flat()
	.filter((spec) => spec.paged)
	.map((spec) => spec.name);

export class Igdataapi implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'igdataapi',
		name: 'igdataapi',
		icon: { light: 'file:igdataapi.svg', dark: 'file:igdataapi.dark.svg' },
		group: ['input'],
		version: 1,
		subtitle: '={{$parameter["operation"] + ": " + $parameter["resource"]}}',
		description:
			'Read public Instagram data that a logged-out visitor sees: profiles, the newest posts of an account, posts and reels, and the comments of a post (beta)',
		defaults: { name: 'igdataapi' },
		inputs: ['main'] as unknown as INodeTypeDescription['inputs'],
		outputs: ['main'] as unknown as INodeTypeDescription['outputs'],
		usableAsTool: true,
		credentials: [{ name: 'igdataapiApi', required: true }],
		properties: [
			{
				displayName: 'Resource',
				name: 'resource',
				type: 'options',
				noDataExpression: true,
				default: 'user',
				options: RESOURCES,
			},
			...RESOURCES.map(({ value: resource }) => ({
				displayName: 'Operation',
				name: 'operation',
				type: 'options' as const,
				noDataExpression: true,
				displayOptions: { show: { resource: [resource] } },
				default: OPERATIONS[resource][0].name,
				options: OPERATIONS[resource].map((spec) => ({
					name: spec.displayName,
					value: spec.name,
					description: `${spec.description}. ${spec.credits}`,
					action: spec.action,
				})),
			})),
			{
				displayName: 'Username',
				name: 'username',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'natgeo',
				description:
					'Instagram username, with or without the leading @, in any case: 1 to 30 letters, digits, dots or underscores',
				displayOptions: { show: { resource: ['user'], operation: ['getUser', 'getUserPosts'] } },
			},
			{
				displayName: 'Usernames',
				name: 'usernames',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'natgeo,nasa,instagram',
				description: 'Usernames, comma separated. At most 100 in one request.',
				displayOptions: { show: { resource: ['user'], operation: ['getUsers'] } },
			},
			{
				displayName: 'Usernames',
				name: 'usernames',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'natgeo,nasa',
				description: 'Usernames, comma separated. At most 20 in one request.',
				displayOptions: { show: { resource: ['user'], operation: ['getUsersPosts'] } },
			},
			{
				displayName: 'Shortcode or URL',
				name: 'shortcode',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'https://www.instagram.com/p/SHORTCODE/',
				description:
					'The shortcode of the post (the part after /p/ or /reel/ in its address; case-sensitive), or the whole address',
				displayOptions: { show: { resource: ['post'], operation: ['getPost', 'getPostComments'] } },
			},
			{
				displayName: 'Shortcodes or URLs',
				name: 'shortcodes',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'SHORTCODE1,https://www.instagram.com/reel/SHORTCODE2/',
				description: 'Shortcodes or post addresses, comma separated. At most 100 in one request.',
				displayOptions: { show: { resource: ['post'], operation: ['getPosts'] } },
			},
			{
				displayName: 'Return All',
				name: 'returnAll',
				type: 'boolean',
				default: false,
				description:
					'Whether to follow next_cursor while Instagram gives one. Every page costs 20 credits; today there is usually only one page.',
				displayOptions: { show: { operation: paged } },
			},
			{
				displayName: 'Limit',
				name: 'limit',
				type: 'number',
				typeOptions: { minValue: 1 },
				default: 50,
				description:
					'Max number of results to return. A page costs the same whatever its size, so the node reads a next page only when the posts so far are fewer than this.',
				displayOptions: { show: { operation: paged, returnAll: [false] } },
			},
			{
				displayName: 'Options',
				name: 'options',
				type: 'collection',
				placeholder: 'Add option',
				default: {},
				displayOptions: { show: { resource: ['user', 'post'] } },
				options: [
					{
						displayName: 'Skip Cache',
						name: 'fresh',
						type: 'boolean',
						default: false,
						description:
							'Whether to bypass the cache and read Instagram again. Costs double for a call with a cached copy. Leave it off unless the data must be seconds old.',
					},
					{
						displayName: 'Include Response Metadata',
						name: 'includeMetadata',
						type: 'boolean',
						default: false,
						description:
							'Whether to add _meta to every item with credits_charged, balance_remaining, cache and next_cursor',
					},
					{
						displayName: 'Max Pages',
						name: 'maxPages',
						type: 'number',
						typeOptions: { minValue: 1 },
						default: 10,
						description:
							'Safety stop for Return All. The node stops after this many pages even if the cursor continues.',
					},
				],
			},
		],
	};

	async execute(this: IExecuteFunctions): Promise<INodeExecutionData[][]> {
		const items = this.getInputData();
		const out: INodeExecutionData[] = [];

		for (let i = 0; i < items.length; i++) {
			try {
				const resource = this.getNodeParameter('resource', i) as string;
				const operation = this.getNodeParameter('operation', i) as string;
				const spec = findOperation(resource, operation);
				const options = this.getNodeParameter('options', i, {}) as IDataObject;

				const params: Params = {
					username: this.getNodeParameter('username', i, '') as string,
					usernames: this.getNodeParameter('usernames', i, '') as string,
					shortcode: this.getNodeParameter('shortcode', i, '') as string,
					shortcodes: this.getNodeParameter('shortcodes', i, '') as string,
					fresh: options.fresh === true ? true : undefined,
				};

				// Built before the first request, so a bad username or shortcode costs nothing.
				const url = spec.path(params);
				const base: IDataObject = {};
				for (const [key, value] of Object.entries(spec.query?.(params) ?? {})) {
					if (value !== undefined && value !== '') base[key] = value;
				}
				if (params.fresh) base.fresh = true;

				const returnAll = spec.paged
					? (this.getNodeParameter('returnAll', i, false) as boolean)
					: false;
				const limit = spec.paged ? (this.getNodeParameter('limit', i, 50) as number) : 0;
				const maxPages = Math.max(1, (options.maxPages as number) ?? 10);
				const includeMetadata = options.includeMetadata === true;

				let cursor: string | undefined;
				let collected = 0;
				let pages = 0;

				do {
					const qs: IDataObject = { ...base };
					if (cursor) qs.cursor = cursor;

					const request: IHttpRequestOptions = {
						method: 'GET',
						baseURL: BASE_URL,
						url,
						qs,
						headers: { accept: 'application/json' },
						json: true,
					};
					const body = (await this.helpers.httpRequestWithAuthentication.call(
						this,
						'igdataapiApi',
						request,
					)) as IDataObject;

					const meta = includeMetadata
						? {
								_meta: {
									credits_charged: body.credits_charged,
									balance_remaining: body.balance_remaining,
									cache: body.cache,
									next_cursor: body.next_cursor,
									request_id: body.request_id,
								},
							}
						: {};

					if (spec.collection === 'single') {
						const single = (body.data as IDataObject) ?? body;
						out.push({ json: { ...single, ...meta }, pairedItem: { item: i } });
						break;
					}

					let rows = Array.isArray(body.data) ? (body.data as IDataObject[]) : [];
					// A page costs the same whatever its size, so the whole page is read;
					// Limit only trims what the node hands on.
					if (spec.paged && !returnAll) rows = rows.slice(0, Math.max(0, limit - collected));
					for (const row of rows) {
						out.push({ json: { ...row, ...meta }, pairedItem: { item: i } });
					}
					collected += rows.length;
					pages += 1;

					// Errors for a batch request name the inputs that were skipped.
					if (Array.isArray(body.errors) && body.errors.length > 0 && includeMetadata) {
						out.push({ json: { _errors: body.errors }, pairedItem: { item: i } });
					}

					cursor = typeof body.next_cursor === 'string' ? body.next_cursor : undefined;
					if (rows.length === 0) break;
				} while (
					spec.paged &&
					cursor &&
					pages < maxPages &&
					(returnAll || collected < limit)
				);
			} catch (error) {
				if (this.continueOnFail()) {
					out.push({
						json: { error: (error as Error).message },
						pairedItem: { item: i },
					});
					continue;
				}
				if (error instanceof NodeOperationError || error instanceof NodeApiError) throw error;
				throw new NodeApiError(this.getNode(), error as never, { itemIndex: i });
			}
		}

		return [out];
	}
}

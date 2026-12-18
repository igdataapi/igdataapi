// igdataapi: typed client for https://api.igdataapi.com, an API for public
// Instagram data. Not affiliated with or endorsed by Instagram or Meta.
// Everything under ./generated comes from openapi.yaml; regenerate with `pnpm generate`.
import { createClient, createConfig, type Client } from './generated/client/index.js';
import * as ops from './generated/sdk.gen.js';

export * from './generated/types.gen.js';
export * from './generated/sdk.gen.js';
export { client } from './generated/client.gen.js';

export interface IgdataapiOptions {
  /** Your key from https://igdataapi.com/dashboard, `ig_live_...`. */
  apiKey: string;
  /** Override for tests or a private deployment. */
  baseUrl?: string;
  /** Custom fetch, for example an instrumented one. */
  fetch?: typeof globalThis.fetch;
}

/**
 * Build a client bound to one API key. The returned object carries every
 * operation from the API reference as a method, already pointed at this client:
 *
 *   const api = igdataapi({ apiKey: process.env.IGDATAAPI_KEY! });
 *   const { data } = await api.getUser({ path: { username: 'natgeo' } });
 *   console.log(data?.data.followers, data?.credits_charged);
 */
export function igdataapi(o: IgdataapiOptions) {
  const client: Client = createClient(createConfig({
    baseUrl: o.baseUrl ?? 'https://api.igdataapi.com',
    headers: { 'x-api-key': o.apiKey },
    ...(o.fetch ? { fetch: o.fetch } : {}),
  }));
  const bind = <F extends (opts: any) => any>(f: F) =>
    ((opts?: Parameters<F>[0]) => f({ ...(opts ?? {}), client })) as unknown as
      (opts?: Omit<NonNullable<Parameters<F>[0]>, 'client'>) => ReturnType<F>;
  return {
    client,
    getMe: bind(ops.getMe),
    listPacks: bind(ops.listPacks),
    createCheckout: bind(ops.createCheckout),
    getUser: bind(ops.getUser),
    getUsers: bind(ops.getUsers),
    getUserPosts: bind(ops.getUserPosts),
    getUsersPosts: bind(ops.getUsersPosts),
    getPost: bind(ops.getPost),
    getPosts: bind(ops.getPosts),
    getPostComments: bind(ops.getPostComments),
  };
}

export type Igdataapi = ReturnType<typeof igdataapi>;

import type {
	IAuthenticateGeneric,
	ICredentialTestRequest,
	ICredentialType,
	INodeProperties,
} from 'n8n-workflow';

export class IgdataapiApi implements ICredentialType {
	name = 'igdataapiApi';

	displayName = 'igdataapi API';

	documentationUrl = 'https://igdataapi.com/docs';

	properties: INodeProperties[] = [
		{
			displayName: 'API Key',
			name: 'apiKey',
			type: 'string',
			typeOptions: { password: true },
			default: '',
			required: true,
			placeholder: 'ig_live_...',
			description:
				'Key from <a href="https://igdataapi.com/dashboard" target="_blank">igdataapi.com/dashboard</a>. New keys start with 1,000 free credits (125 calls), no card.',
		},
	];

	authenticate: IAuthenticateGeneric = {
		type: 'generic',
		properties: {
			headers: {
				'x-api-key': '={{$credentials.apiKey}}',
			},
		},
	};

	/** Free call. It reports the balance, so a green tick also proves there are credits. */
	test: ICredentialTestRequest = {
		request: {
			baseURL: 'https://api.igdataapi.com',
			url: '/v1/me',
		},
	};
}

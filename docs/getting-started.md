# Acme Docs

> Complete documentation for Acme, a developer platform for building AI integrations.

## Guides

- [Getting Started](/docs/getting-started): Install and configure the SDK in under 5 minutes.
- [Authentication](/docs/auth): API keys, OAuth 2.0 flows, and token scopes.

---

# Getting Started

Install the package with npm:

```bash
npm install @acme/sdk
```

Create your first client:

```js
import { AcmeClient } from '@acme/sdk';
const client = new AcmeClient({ apiKey: process.env.ACME_API_KEY });
```

---

# Authentication

All requests require a Bearer token in the Authorization header...

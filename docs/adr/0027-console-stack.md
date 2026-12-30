# Build the console as a React single-page application

Use React 19, Vite and TypeScript in strict mode. TanStack Router handles routing. TanStack Query manages server state and caching through the [generated TypeScript client](0023-api-contract-and-clients.md). Use Tailwind CSS v4 and shadcn/ui components built on Radix.

The authenticated console has no current need for server-side rendering. The API serves the built application and Vite proxies API requests during development, preserving [same-origin sessions](0017-browser-sessions.md). This avoids a separate Next.js runtime. Choosing customizable components over Material UI gives us control over financial displays at the cost of maintaining the components and integrating several libraries.

## Acceptance evidence

Exercise a protected view through the development proxy and the built console. Verify a balance of `"9007199254740993"` Minor Units formats exactly under the [money rules](0004-money-as-integer-minor-units.md). After switching from Tenant A to Tenant B in the same browser, verify the view shows B's distinct balance and never displays A's cached data to B, even while B's request is pending.

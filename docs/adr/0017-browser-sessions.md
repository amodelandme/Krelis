# Serve the console and browser sessions from the API origin

In v1 the API host serves the built console and issues an `HttpOnly`, `Secure`, `SameSite=Strict` session cookie after [human sign-in](0016-human-sign-in.md). During development the Vite proxy preserves a single browser origin. Keep access and refresh tokens out of JavaScript. Require anti-forgery validation on state-changing requests authenticated by cookie.

Sharing an origin avoids operating a separate backend for the frontend or managing OAuth tokens in the console. It couples console hosting to the API origin. Revisit if the console must run on a separate origin. Session lifetime and identity provider selection remain open. ADR-016 governs renewal and revocation.

## Acceptance evidence

Verify the issued session cookie has all three attributes. With a valid session and permission, submit an otherwise valid change without anti-forgery proof and again with invalid proof. Both must fail without changing the target. Submit the same change with valid proof and verify it succeeds. A missing session could otherwise explain both denials.

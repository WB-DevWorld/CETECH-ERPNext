# ADR-0015: Staff sign in with AccessLobby through the Bridge, beside their password

- Status: Accepted for connecting staging ERPNext to AccessLobby (Frank, 24 Dec 2026). How it works is the assistant's choice. Built behind a switch that starts off. On at staging since 24 Dec 2026, where a real sign-in worked; off on production.
- Date: 2026-12-24

## Context
AccessLobby is the companies' own sign-in service. Its integration contract asks of every application: the code flow with PKCE, a check of entry before anyone is let in, people recognised by a lasting person number and never by email, and sessions that end when AccessLobby ends them.

ERPNext's own Social Login Key does none of these: it sends no PKCE proof, finds or makes users by email address, and keeps its session whatever happens at the sign-in service.

## Decision
1. **The code lives in the Bridge** (`cetech_commerce_bridge/signin/`). The Bridge is the app that talks to other systems; the PIM talks to none but AI providers. A third app for this alone would break ADR-0003.
2. **The password stays.** The Administrator can use only the password, so a fault at AccessLobby never locks everyone out.
3. **Nobody is made or found.** A member of staff who is signed in with their password connects their own AccessLobby account, once. The link holds AccessLobby's person number. AccessLobby gives no roles here.
4. **A session opened with AccessLobby is watched.** It is asked about at most every 30 seconds, ends at once on AccessLobby's signed message, and works on for at most 90 seconds without an answer.
5. **One registration for each site**, access by grant only. Staging and production never share a client ID.

## Consequences
- Off until a System Manager ticks **AccessLobby Settings**, after the connection's row in [CONNECTIONS.md](../CONNECTIONS.md). Production needs Frank's word and its own registration.
- ERPNext's own second sign-in step guards the password only; it is not asked on this route.
- With an AccessLobby outage, people who came in that way wait or use their password.
- The addresses below `/signin/accesslobby` are registered at AccessLobby and cannot change afterwards.
- Set-up and what staff see: the Bridge's `docs/SIGN_IN.md`.

## Alternatives rejected
- ERPNext's Social Login Key: breaks the contract in the three ways above.
- A sign-in proxy in front of ERPNext: every shop, webhook and till call would pass through it, and ERPNext would still need to trust a header for who the person is.
- A separate app: one more repository, version and image row for about a thousand lines (ADR-0003).

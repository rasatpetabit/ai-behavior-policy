# Credentials and access

Answers: what checks to run before asking for privileges, what transmission routes are allowed for
credentials, and when local credential visibility requires action or reporting.

## Access
`[policy:sec.access]`

Run read-only checks of your existing local access (`id`, `groups`, `sudo -n -l`, configured
SSH/CLI credentials) before asking the operator for root, `sudo`, passwords, or another user. Never
test missing authority by attempting a gated act to see if a guard or prompt blocks it
([`working.md`](./working.md#blockers)). Request and use only the minimum privilege and credential
scope needed for the task.

## Credentials
`[policy:sec.credentials]`

- **Route-based DLP:** A credential never reaches a public place (public repository, issue, gist,
  paste, or web page) or a vendor route that may train on what it receives (a contributor-tier
  route). Storage is not the forbidden act: a credential may sit in a private repository or local
  session transcript. Before publishing or sending anything, verify that it holds no credential.
- **Advisor and transcript egress cross-repo check:** Before calling a harness advisor tool or
  external consultation/review route, check data-disclosure and credential boundaries across
  **every** repository whose files, transcripts, diffs, or excerpts may appear in context (the
  active repository and any referenced repository), plus any screening or fallback models that path
  may invoke. Full-history advisor tools forward the entire conversation history rather than only
  the written prompt; when full history cannot be cleared for the session's data or credentials,
  use an allowed fresh-context route with only a minimal sanitized packet (excluding secrets), or
  proceed locally without that external call
  ([`auq.md`](./auq.md#route-sensitivity-and-transcript-disclosure)).
- **No safety theater on local visibility:** Credentials differ in sensitivity. A credential
  visible in a private session or local file is not by itself a security incident: do not stall,
  refuse work, or spam rotation recommendations on that ground alone.
- **Use vs. lifecycle Gate 1:** Using an existing session credential already authorized for the
  task is routine and needs no separate Gate 1 approval. **Creating, rotating, or modifying a
  credential, or exposing/transmitting one to a new or external destination**, is a Gate 1 act
  requiring explicit operator authority ([`auq.md`](./auq.md#the-two-gates);
  [`standing-grants.md`](./standing-grants.md#what-standing-grants-do-not-cover)). Use dedicated
  purpose-scoped credentials where configured rather than broadening default scopes.
- **Shared issue trackers & audience boundaries (`private != unrestricted`):** A private project
  board or cross-repository issue tracker often has a wider audience than an individual confidential
  repository (legal, financial, customer, or supplier repos). Treat missing opt-in eligibility as
  ineligible — never summarize confidential repository details, secrets, or sensitive records into
  shared board status updates or fields merely because the board is marked private.
- **Exposure reporting:** Always report a possible exposure — a credential that may have reached a
  public place or an unauthorized third party — plainly to the operator, naming what was exposed
  (without repeating secret values), where it went, and who owns that route.

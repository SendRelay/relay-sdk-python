# Changelog

## 1.18.0 — 2026-12-22

- **Security:** `verify_webhook_signature` (and `webhooks.verify_signature`) now refuses a missing, empty, blank or `whsec_`-only secret with `Missing webhook secret`. Before, an unset `RELAY_WEBHOOK_SECRET` passed as an empty string gave an empty key, so anyone could forge a valid signature. Check that your secret is set wherever your webhook handler runs.
- `TrackingLinkRequest` in `sendrelay.types` describes what `tasks.tracking_link` takes, including `orderReference`, `recipientName` and `displayName`, which personalise the page. `TrackingLinkResponse` has them too.

## 1.17.0 — 2026-12-17

- Individual accounts: people who signed up as "Just me" from a first-party app such as SendGo. `relay.account.get()` returns `kind` (`BUSINESS` or `INDIVIDUAL`; missing from older servers, read it as `BUSINESS`), `limits` (an individual's wallet cap, daily spend and daily deliveries, with today's use, in kobo; null for businesses) and `verification.individual` (where their `phone` and `identity` steps stand). `AccountLimits` and `AccountIndividualVerification` are in `sendrelay.types`.
- `account.verification.updated` webhook event: an account's verification changed (`developerId`, `kind`, `liveEnabled`, `verification`).
- New error codes, raised as `ApiError` like the rest: `INDIVIDUAL_ACCOUNT`, `INDIVIDUAL_TASK_TYPE_NOT_ALLOWED`, `INDIVIDUAL_WALLET_ONLY`, `DAILY_LIMIT_REACHED` and `WALLET_LIMIT_REACHED`. Business accounts never get them.

## 1.16.0 — 2026-11-23

- `account.get()`: the key's account: whether live keys work (`liveEnabled`), its `verification` (`status`, the profile fields still `missing`, `verifyUrl`) and its tracking page `branding`. Works for a live key before the business is verified, as do the wallet methods.
- `account.update_branding(body)` and `account.create_logo_upload(body)`: edit the tracking page's name, logo, colour, contacts and store link, the same settings as the dashboard's **Tracking page**. `None` empties a field. Needs a key with `branding:write`.
- `wallet.get()`, `wallet.list_transactions(**query)` and `wallet.list_all_transactions(**query)`: the balance live tasks are paid from, and its history, filterable by `type` and `taskId`.
- `wallet.create_topup(body, idempotency_key=...)` and `wallet.get_topup(topup_id)`: top the wallet up through SendRelay's hosted checkout (card, bank transfer or USSD), for a connected app's key with `wallet:topup`. `get_topup` checks with the payment provider first, so it settles a paid top-up without waiting for the webhook.
- `api_key.revoke()`: revoke the key making the call, for an app someone disconnects.
- All of these on `AsyncRelay` too.

## 1.15.0 — 2026-11-16

- Errands with work stages: `taskType: "ERRAND"` takes the stage types `PURCHASE`, `PAYMENT`, `QUEUE`, `INSPECTION` and `CUSTOM` beside `PICKUP` and `DROPOFF`, with their fields on `Stage` (`PurchaseItem`, `ErrandQuestion`, `OpeningHours`). `Errand.queue`, `Errand.purchase`, `Errand.payment`, `Errand.inspection`, `Errand.custom`, `Errand.pickup` and `Errand.dropoff` build the same dicts. See [errands](https://docs.sendrelay.com.ng/errands).
- `priceLimit` and `approvals` on create and quote. An errand quote returns `pricing` (`ErrandQuotePricing`), `schedule` (`TaskSchedule`), `warnings` (`ErrandWarning`) and `stages`; create returns `errand`, `schedule`, `warnings` and `approvals`; tasks carry `errand`.
- `errands.options()`, `tasks.approvals(task_id)`, `tasks.decide_approval(task_id, approval_id, body)`, `tasks.skip_stage(task_id, stage_index)` and `tasks.view_file(task_id, file_url)`, sync and async. `tasks.update()` also changes an errand stop's `items` or `questions`.
- Other task types are unchanged.

## 1.14.0 — 2026-11-15

- `tasks.get_by_external_id(external_id)` (sync and async): the task with the `externalId` you gave it at create, as `get` returns it, or `None` if none has it (`GET /v1/sdk/tasks/by-external-id/{externalId}`). The reference is percent-encoded, so it can hold a slash.

## 1.13.0 — 2026-11-15

- Pooled delivery: `taskType` `POOLED_DELIVERY` and `window` (`PooledWindowRequest`) on `client.tasks.create()` and `client.tasks.quote()`. A quote without a window returns `windows` (`PooledQuoteWindow`): each upcoming wave with its status, times, price range and `quoteId`. Pooled tasks carry `window` (`TaskPooledWindow`) and their pricing gains `kind` `RANGE`, `maxTotal`, `minTotal`, `finalTotal` and `finalAt`. Other task types are unchanged. See [pooled delivery](https://docs.sendrelay.com.ng/concepts/pooled-delivery).
- `simulationOutcome` `POOLING_SOLO` for test pooled deliveries, and the `task.pooling.grouped` and `task.pooling.solo` webhook events.
- `BULK_DELIVERY` is refused by create and quote (`TASK_TYPE_RENAMED`); older tasks keep it.

## 1.12.0 — 2026-11-14

- `VehicleType` no longer includes `BIKE`; use `MOTORCYCLE`. The API now rejects `BIKE` with a 400, and the presence map no longer returns a `BIKE` count. See the [changelog](https://docs.sendrelay.com.ng/changelog).

## 1.11.0 — 2026-11-09

- `requirements` on `Task` and `TaskQuoteResponse` (`TaskRequirements`): each vehicle SendRelay looks for and the equipment a rider on it needs, for example a box on a motorcycle for food. See [the box a task needs](https://docs.sendrelay.com.ng/concepts/dispatch#the-box-a-task-needs).
- `client.presence.get()` takes a job: `taskType`, `vehicleType` (a list, sent comma-separated), `hasBox`, `hasRefrigeration`, `hasAirConditioning`, `estimatedWeight` and `estimatedSize`, with the quote's meanings. It then counts only riders who could take that job and returns `requirements`. Without `taskType` the map is unchanged.

## 1.10.0 — 2026-11-08

- `relay.events.list()` and `relay.events.list_all()`: the event log, every event for your account and mode, kept for 30 days. `types` filters by event type.
- `relay.tasks.events(task_id)`: every event about one task, oldest first.
- `relay.claims`: insurance claims on a task, for insured goods lost, stolen or damaged after collection. `get`, `create_upload` (a URL to PUT one photo or PDF to), `file`, `respond` and `withdraw`, on `SendRelay` and `AsyncRelay`. Live keys only.
- `relay.webhooks.redeliver(webhook_id, {"eventId": ...})`: send a logged event to an endpoint again, with the same id.
- `updatedSince` on `tasks.list()` and `list_all()`: tasks changed since a time, in `updatedAt` order, for reconciliation jobs.
- `revision` and `currency` on tasks. Task events carry `data["revision"]`: apply an event only if it is higher than the revision you stored.
- `tasks.update(task_id, body)` edits notes, externalId, and a stop's instructions and contact; `tasks.tracking_link(task_id, body=None)` returns a hosted tracking page. Tasks return `requirePhoto`.

## 1.9.0 — 2026-11-06

- Insurance on tasks: `"insured": False` on create and quote turns it off for that task. It is on by default.
- `insuranceFee` and `insuredValue` on quote and create pricing. The premium is now its own line: VAT applies to it, and fare premiums and the platform fee no longer do.

## 1.8.0 — 2026-11-03

- Keep looking for a rider and scheduled pickups ([dispatch strategies](https://docs.sendrelay.com.ng/tasks/keep-looking-and-scheduling)).
- `dispatch` on create and quote (`DispatchRequest`), `task["dispatch"]` (`TaskDispatch`) with the search window, and the `SCHEDULED` and `SEARCHING` statuses are typed.
- `relay.tasks.simulate_advance(task_id)` (sync and asyncio, test keys) starts a booking's search now.
- Task requests accept an optional `reference` on items, and optional `countryCode` (ISO 3166-1 alpha-2) and `postalCode` on stage locations. They are returned on the task when sent, and not used in pricing yet.
- Statuses and webhook event types this version doesn't list arrive as their raw strings; `TaskStatus` is now typed as known values or `str`. SendRelay will add task statuses (for example for tasks that keep searching for a rider), so treat a status you don't recognise as still in progress.

## 1.7.0 — 2026-10-29

- First release, versioned with the other SendRelay server SDKs (they move together). Matches the shared SDK conformance suite (packages/sdks/conformance).

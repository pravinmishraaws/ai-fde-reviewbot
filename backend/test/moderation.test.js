// Run with: npm test   (uses an in-memory SQLite DB, no MySQL needed)
const { test, before, after } = require("node:test");
const assert = require("node:assert");
const { Sequelize } = require("sequelize");

process.env.JWT_SECRET = "test-secret";
process.env.AGENT_API_KEY = "test-agent-key";
process.env.AUTO_APPROVE_MIN_CONFIDENCE = "0.9";

const createApp = require("../src/app");

let server, base;
const agent = { "Content-Type": "application/json", "x-agent-key": "test-agent-key" };

async function login(email, password) {
  const res = await fetch(`${base}/api/users/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return (await res.json()).token;
}

before(async () => {
  const sequelize = new Sequelize({ dialect: "sqlite", storage: ":memory:", logging: false });
  const app = await createApp(sequelize);
  server = app.listen(0);
  base = `http://localhost:${server.address().port}`;
});

after(() => server.close());

test("public review list shows only approved reviews", async () => {
  const reviews = await (await fetch(`${base}/api/reviews/1`)).json();
  assert.ok(reviews.length > 0);
  assert.ok(reviews.every((r) => r.status === undefined), "status is not exposed publicly");
  assert.ok(!reviews.some((r) => r.comment.includes("BEST PRICE")), "pending spam is hidden");
});

test("agent endpoints reject a missing or wrong key", async () => {
  assert.strictEqual((await fetch(`${base}/api/moderation/pending`)).status, 401);
  const wrong = await fetch(`${base}/api/moderation/pending`, { headers: { "x-agent-key": "nope" } });
  assert.strictEqual(wrong.status, 401);
});

test("agent sees pending reviews without personal user data", async () => {
  const pending = await (await fetch(`${base}/api/moderation/pending?limit=50`, { headers: agent })).json();
  assert.strictEqual(pending.length, 11);
  for (const r of pending) {
    assert.deepStrictEqual(Object.keys(r).sort(), ["bookAuthor", "bookTitle", "comment", "rating", "reviewId"]);
  }
});

test("policy: confident approve publishes, reject never auto-hides", async () => {
  const pending = await (await fetch(`${base}/api/moderation/pending?limit=50`, { headers: agent })).json();
  const [first, second, third] = pending;

  const post = (id, body) =>
    fetch(`${base}/api/moderation/reviews/${id}/recommendation`, { method: "POST", headers: agent, body: JSON.stringify(body) });

  const a = await (await post(first.reviewId, { decision: "approve", reason: "On-topic, constructive.", confidence: 0.95 })).json();
  assert.strictEqual(a.status, "approved");
  assert.strictEqual(a.moderatedBy, "agent");

  const b = await (await post(second.reviewId, { decision: "approve", reason: "Probably fine.", confidence: 0.6 })).json();
  assert.strictEqual(b.status, "flagged", "low-confidence approve goes to a human");

  const c = await (await post(third.reviewId, { decision: "reject", reason: "Spam link.", confidence: 0.99 })).json();
  assert.strictEqual(c.status, "flagged", "even a confident reject goes to a human");

  const again = await post(first.reviewId, { decision: "reject", reason: "x", confidence: 1 });
  assert.strictEqual(again.status, 409, "a review can only be recommended once");

  const bad = await post(pending[3].reviewId, { decision: "delete_everything", reason: "x", confidence: 1 });
  assert.strictEqual(bad.status, 400);
});

test("only moderators can see the queue and make the final call", async () => {
  const readerToken = await login("john@example.com", "password123");
  const readerRes = await fetch(`${base}/api/moderation/queue`, { headers: { Authorization: `Bearer ${readerToken}` } });
  assert.strictEqual(readerRes.status, 403);

  const modToken = await login("mod@example.com", "moderator123");
  const mod = { "Content-Type": "application/json", Authorization: `Bearer ${modToken}` };
  const queue = await (await fetch(`${base}/api/moderation/queue`, { headers: mod })).json();
  const flagged = queue.find((r) => r.status === "flagged");
  assert.ok(flagged && flagged.aiReason, "flagged review carries the agent's reason");

  const res = await fetch(`${base}/api/moderation/reviews/${flagged.id}/decision`, {
    method: "POST", headers: mod, body: JSON.stringify({ status: "rejected" }),
  });
  assert.deepStrictEqual(await res.json(), { reviewId: flagged.id, status: "rejected", moderatedBy: "human" });
});

test("a new review from a reader starts as pending", async () => {
  const token = await login("john@example.com", "password123");
  const res = await fetch(`${base}/api/reviews`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ bookId: 1, comment: "Solid read.", rating: 4 }),
  });
  assert.strictEqual(res.status, 201);
  assert.strictEqual((await res.json()).review.status, "pending");
});

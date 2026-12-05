const crypto = require("crypto");

// Service-to-service auth for the AI agent: it sends `x-agent-key: <AGENT_API_KEY>`.
// The agent never gets a user JWT and never touches the database directly.
module.exports = (req, res, next) => {
  const expected = process.env.AGENT_API_KEY;
  if (!expected) {
    return res.status(503).json({ message: "Agent API is disabled. Set AGENT_API_KEY to enable it." });
  }

  const provided = req.header("x-agent-key") || "";
  const valid =
    provided.length === expected.length &&
    crypto.timingSafeEqual(Buffer.from(provided), Buffer.from(expected));

  if (!valid) return res.status(401).json({ message: "Invalid agent key" });
  next();
};

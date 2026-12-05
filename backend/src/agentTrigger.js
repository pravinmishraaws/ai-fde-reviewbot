// When a reader posts a review, ask ReviewBot (on AgentCore Runtime) to moderate.
// Fire-and-forget: the reader never waits for the AI, and if the agent is down the review
// simply stays "pending" for a human. Disabled unless AGENT_RUNTIME_NAME is set (local dev).
const crypto = require("crypto");
const { BedrockAgentCoreClient, InvokeAgentRuntimeCommand } = require("@aws-sdk/client-bedrock-agentcore");
const { BedrockAgentCoreControlClient, ListAgentRuntimesCommand } = require("@aws-sdk/client-bedrock-agentcore-control");

const region = process.env.AWS_REGION || "eu-central-1";
let runtimeArn = process.env.AGENT_RUNTIME_ARN || null;

// Look the runtime up by name once, so Terraform doesn't need to know its ARN.
async function resolveRuntimeArn() {
  if (runtimeArn) return runtimeArn;
  const control = new BedrockAgentCoreControlClient({ region });
  let nextToken;
  do {
    const page = await control.send(new ListAgentRuntimesCommand({ nextToken }));
    const match = (page.agentRuntimes || []).find((r) => r.agentRuntimeName === process.env.AGENT_RUNTIME_NAME);
    if (match) return (runtimeArn = match.agentRuntimeArn);
    nextToken = page.nextToken;
  } while (nextToken);
  throw new Error(`AgentCore runtime "${process.env.AGENT_RUNTIME_NAME}" not found in ${region}`);
}

function triggerModeration() {
  if (!process.env.AGENT_RUNTIME_NAME && !process.env.AGENT_RUNTIME_ARN) return;

  resolveRuntimeArn()
    .then((arn) =>
      new BedrockAgentCoreClient({ region }).send(
        new InvokeAgentRuntimeCommand({
          agentRuntimeArn: arn,
          runtimeSessionId: `review-${crypto.randomUUID()}`, // must be 33+ characters
          contentType: "application/json",
          payload: Buffer.from(JSON.stringify({ limit: 20 })),
        })
      )
    )
    .then(() => console.log("🤖 ReviewBot finished a moderation run"))
    .catch((err) => console.error("🤖 ReviewBot trigger failed (review stays pending):", err.message));
}

module.exports = { triggerModeration };

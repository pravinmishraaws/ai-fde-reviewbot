// The autonomy policy agreed with the client (docs/design.md), written as plain code.
// The model only *recommends*. This function decides what actually happens.
//
//   approve + high confidence  -> published automatically
//   everything else            -> flagged for a human moderator
//
// The agent can never reject (hide) a review on its own: a wrong reject silences a real reader.

const AUTO_APPROVE_MIN_CONFIDENCE = Number(process.env.AUTO_APPROVE_MIN_CONFIDENCE || 0.9);

function applyPolicy({ decision, confidence }) {
  if (decision === "approve" && confidence >= AUTO_APPROVE_MIN_CONFIDENCE) {
    return { status: "approved", moderatedBy: "agent" };
  }
  return { status: "flagged", moderatedBy: null };
}

module.exports = { applyPolicy, AUTO_APPROVE_MIN_CONFIDENCE };

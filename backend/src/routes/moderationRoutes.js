const express = require("express");
const router = express.Router();
const authMiddleware = require("../middleware/authMiddleware");
const agentKeyMiddleware = require("../middleware/agentKeyMiddleware");

module.exports = (sequelize) => {
  const moderationController = require("../controllers/moderationController")(sequelize);
  const moderatorOnly = require("../middleware/moderatorMiddleware")(sequelize);

  // The AI agent's tools: read pending reviews, submit a recommendation. Nothing else.
  router.get("/pending", agentKeyMiddleware, moderationController.listPending);
  router.post("/reviews/:id/recommendation", agentKeyMiddleware, moderationController.submitRecommendation);

  // The human moderator: see the queue, make the final call.
  router.get("/queue", authMiddleware, moderatorOnly, moderationController.getQueue);
  router.post("/reviews/:id/decision", authMiddleware, moderatorOnly, moderationController.decide);

  return router;
};

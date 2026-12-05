const { DataTypes } = require("sequelize");

module.exports = (sequelize) => {
  return sequelize.define("Review", {
    id: { type: DataTypes.INTEGER, autoIncrement: true, primaryKey: true },
    userId: { type: DataTypes.INTEGER, allowNull: false },
    bookId: { type: DataTypes.INTEGER, allowNull: false },
    comment: { type: DataTypes.TEXT, allowNull: false },
    rating: { type: DataTypes.FLOAT, allowNull: false },
    username: { type: DataTypes.STRING, allowNull: false }, // Ensure username is always stored
    createdAt: { type: DataTypes.DATE, defaultValue: DataTypes.NOW }, // Ensure timestamps are auto-generated

    // Moderation: every new review starts as "pending" and is only public once "approved".
    status: {
      type: DataTypes.ENUM("pending", "approved", "flagged", "rejected"),
      allowNull: false,
      defaultValue: "pending",
    },
    // What the AI agent recommended (null until the agent has looked at it)
    aiDecision: { type: DataTypes.ENUM("approve", "flag", "reject"), allowNull: true },
    aiReason: { type: DataTypes.TEXT, allowNull: true },
    aiConfidence: { type: DataTypes.FLOAT, allowNull: true },
    // Who made the final call: "agent" (auto-approved) or "human" (moderator)
    moderatedBy: { type: DataTypes.ENUM("agent", "human"), allowNull: true },
  });
};

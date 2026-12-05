const UserModel = require("../models/User");

// Use after authMiddleware: only users with isModerator=true may continue.
module.exports = (sequelize) => {
  const User = UserModel(sequelize);

  return async (req, res, next) => {
    const user = await User.findByPk(req.user.userId);
    if (!user || !user.isModerator) {
      return res.status(403).json({ message: "Moderators only" });
    }
    next();
  };
};

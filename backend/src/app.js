const express = require("express");
const cors = require("cors");

// Builds the Express app on top of an initialized Sequelize instance.
async function createApp(sequelize) {
  const app = express();
  app.use(express.json());

  // Read allowed origins from environment variables
  const allowedOrigins = process.env.ALLOWED_ORIGINS ? process.env.ALLOWED_ORIGINS.split(",") : ["http://localhost:3000"];

  app.use(cors({
    origin: function (origin, callback) {
      if (!origin || allowedOrigins.includes(origin)) {
        callback(null, true); // Allow requests from valid origins
      } else {
        callback(new Error("CORS policy: Not allowed by server"));
      }
    },
    credentials: true,
  }));

  // Load models
  const User = require("./models/User")(sequelize);
  const Book = require("./models/Book")(sequelize);
  const Review = require("./models/Review")(sequelize);

  // Sync database in the correct order (Users -> Books -> Reviews)
  await User.sync({ alter: true });
  await Book.sync({ alter: true });
  await Review.sync({ alter: true });
  console.log("✅ Database schema updated successfully!");

  await require("./data/seed")({ User, Book, Review });

  // Register API routes
  app.use("/api/users", require("./routes/userRoutes")(sequelize));
  app.use("/api/books", require("./routes/bookRoutes")(sequelize));
  app.use("/api/reviews", require("./routes/reviewRoutes")(sequelize));
  app.use("/api/moderation", require("./routes/moderationRoutes")(sequelize));

  // Health check route
  app.get("/", (req, res) => {
    res.send("📚 Book Review API is running...");
  });

  return app;
}

module.exports = createApp;

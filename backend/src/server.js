require("dotenv").config();
// On your laptop (DB_DIALECT=sqlite) the public demo values fill in what is missing. Never on a server.
if (process.env.DB_DIALECT === "sqlite") require("dotenv").config({ path: ".env.example" });
const initializeDatabase = require("./config/db");
const createApp = require("./app");

async function startServer() {
  try {
    const sequelize = await initializeDatabase();
    const app = await createApp(sequelize);

    const PORT = process.env.PORT || 5000;
    app.listen(PORT, () => console.log(`🚀 Server running on port ${PORT}`));
  } catch (error) {
    console.error("❌ Server startup failed:", error);
  }
}

// Start the server
startServer();

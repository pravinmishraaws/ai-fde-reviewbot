const { Sequelize } = require("sequelize");
require("dotenv").config();

// DB_DIALECT=mysql (default, used with Docker Compose / RDS) or sqlite (zero-setup local mode).
function createSequelize() {
  if (process.env.DB_DIALECT === "sqlite") {
    return new Sequelize({
      dialect: "sqlite",
      storage: process.env.DB_STORAGE || "book_review.sqlite",
      logging: false,
    });
  }

  return new Sequelize(process.env.DB_NAME, process.env.DB_USER, process.env.DB_PASS, {
    host: process.env.DB_HOST,
    dialect: "mysql",
    port: process.env.DB_PORT || 3306,
    logging: false,
    // SSL is on by default (Azure MySQL / RDS). Set DB_SSL=false for a plain local MySQL.
    dialectOptions: process.env.DB_SSL === "false" ? {} : {
      ssl: {
        require: true,
        rejectUnauthorized: false, // Required for Azure MySQL SSL connections
      },
    },
  });
}

async function initializeDatabase() {
  const sequelize = createSequelize();
  try {
    await sequelize.authenticate();
    console.log(`Database connected (${sequelize.getDialect()})`);
    return sequelize;
  } catch (error) {
    console.error("Database initialization failed:", error);
    process.exit(1);
  }
}

module.exports = initializeDatabase;

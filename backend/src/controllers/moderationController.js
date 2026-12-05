const ReviewModel = require("../models/Review");
const BookModel = require("../models/Book");
const { applyPolicy } = require("../moderationPolicy");

const DECISIONS = ["approve", "flag", "reject"];

module.exports = (sequelize) => {
  const Review = ReviewModel(sequelize);
  const Book = BookModel(sequelize);

  // Only what the agent needs to judge a review. No user IDs, names or emails.
  const toAgentView = (review, book) => ({
    reviewId: review.id,
    bookTitle: book ? book.title : null,
    bookAuthor: book ? book.author : null,
    rating: review.rating,
    comment: review.comment,
  });

  return {
    // ---------- Agent endpoints (x-agent-key) ----------

    listPending: async (req, res) => {
      try {
        const limit = Math.min(Number(req.query.limit) || 10, 50);
        const reviews = await Review.findAll({
          where: { status: "pending" },
          order: [["createdAt", "ASC"]],
          limit,
        });
        const books = await Book.findAll({ where: { id: [...new Set(reviews.map((r) => r.bookId))] } });
        const bookById = Object.fromEntries(books.map((b) => [b.id, b]));
        res.json(reviews.map((r) => toAgentView(r, bookById[r.bookId])));
      } catch (error) {
        res.status(500).json({ message: "Server error", error });
      }
    },

    submitRecommendation: async (req, res) => {
      try {
        const { decision, reason, confidence } = req.body;
        const conf = Number(confidence);

        if (!DECISIONS.includes(decision) || !reason || Number.isNaN(conf) || conf < 0 || conf > 1) {
          return res.status(400).json({
            message: "Body must be { decision: approve|flag|reject, reason: string, confidence: 0..1 }",
          });
        }

        const review = await Review.findByPk(req.params.id);
        if (!review) return res.status(404).json({ message: "Review not found" });
        if (review.status !== "pending") {
          return res.status(409).json({ message: `Review is already ${review.status}` });
        }

        const outcome = applyPolicy({ decision, confidence: conf });
        await review.update({
          aiDecision: decision,
          aiReason: String(reason).slice(0, 1000),
          aiConfidence: conf,
          ...outcome,
        });

        res.json({ reviewId: review.id, recommendation: decision, ...outcome });
      } catch (error) {
        res.status(500).json({ message: "Server error", error });
      }
    },

    // ---------- Moderator endpoints (JWT + isModerator) ----------

    getQueue: async (req, res) => {
      try {
        const reviews = await Review.findAll({
          where: { status: ["flagged", "pending"] },
          order: [["createdAt", "ASC"]],
        });
        const books = await Book.findAll({ where: { id: [...new Set(reviews.map((r) => r.bookId))] } });
        const bookById = Object.fromEntries(books.map((b) => [b.id, b]));
        res.json(
          reviews.map((r) => ({
            ...r.toJSON(),
            bookTitle: bookById[r.bookId] ? bookById[r.bookId].title : null,
          }))
        );
      } catch (error) {
        res.status(500).json({ message: "Server error", error });
      }
    },

    decide: async (req, res) => {
      try {
        const { status } = req.body;
        if (!["approved", "rejected"].includes(status)) {
          return res.status(400).json({ message: "status must be 'approved' or 'rejected'" });
        }

        const review = await Review.findByPk(req.params.id);
        if (!review) return res.status(404).json({ message: "Review not found" });

        await review.update({ status, moderatedBy: "human" });
        res.json({ reviewId: review.id, status, moderatedBy: "human" });
      } catch (error) {
        res.status(500).json({ message: "Server error", error });
      }
    },
  };
};

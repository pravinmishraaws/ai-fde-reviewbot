"use client";
import { useState, useEffect } from "react";
import { fetchModerationQueue, decideReview } from "../../services/api";
import { useUser } from "../../context/UserContext";

const BADGE = {
  approve: "bg-green-100 text-green-800",
  flag: "bg-yellow-100 text-yellow-800",
  reject: "bg-red-100 text-red-800",
};

export default function ModerationQueue() {
  const { user } = useUser();
  const [reviews, setReviews] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    fetchModerationQueue()
      .then(setReviews)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (user?.isModerator) load();
  }, [user]);

  const handleDecision = async (reviewId, status) => {
    setError(null);
    try {
      await decideReview(reviewId, status);
      setReviews(reviews.filter((r) => r.id !== reviewId));
    } catch (err) {
      setError(err.message);
    }
  };

  if (!user?.isModerator) {
    return <p className="text-center p-6">Moderators only. Please log in with a moderator account.</p>;
  }

  return (
    <div className="min-h-screen p-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Moderation Queue</h1>
        <button onClick={load} className="text-blue-600 hover:underline">Refresh</button>
      </div>
      <p className="text-gray-600 mt-1">
        ReviewBot recommends. You decide. Reviews are only published once approved.
      </p>
      {error && <p className="text-red-500 mt-2">{error}</p>}

      {loading ? (
        <p className="mt-4">Loading...</p>
      ) : reviews.length === 0 ? (
        <p className="mt-4">🎉 Queue is empty.</p>
      ) : (
        <ul className="mt-4">
          {reviews.map((review) => (
            <li key={review.id} className="border p-4 my-3 rounded">
              <div className="flex justify-between">
                <p className="font-bold">
                  {review.username} on <span className="italic">{review.bookTitle}</span>
                </p>
                <p className="text-sm">⭐ {review.rating}/5</p>
              </div>
              <p className="mt-2">{review.comment}</p>

              <div className="mt-3 p-3 bg-gray-50 rounded text-sm">
                {review.aiDecision ? (
                  <>
                    <span className={`px-2 py-1 rounded font-semibold ${BADGE[review.aiDecision]}`}>
                      AI: {review.aiDecision}
                    </span>
                    <span className="ml-2 text-gray-600">
                      confidence {Math.round(review.aiConfidence * 100)}%
                    </span>
                    <p className="mt-2 text-gray-700">{review.aiReason}</p>
                  </>
                ) : (
                  <span className="text-gray-500">Waiting for ReviewBot...</span>
                )}
              </div>

              <div className="mt-3 space-x-2">
                <button
                  onClick={() => handleDecision(review.id, "approved")}
                  className="bg-green-600 text-white px-4 py-1 rounded hover:bg-green-700"
                >
                  Approve
                </button>
                <button
                  onClick={() => handleDecision(review.id, "rejected")}
                  className="bg-red-600 text-white px-4 py-1 rounded hover:bg-red-700"
                >
                  Reject
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

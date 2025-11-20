import React, { useEffect, useState } from "react";

function Row({ r }) {
  return (
    <tr>
      <td style={{ padding: 8 }}>{r.user_name}</td>
      <td style={{ padding: 8 }}>{r.product_name}</td>
      <td style={{ padding: 8 }}>{r.product_review}</td>
      <td style={{ padding: 8 }}>
        {new Date(r.created_at).toLocaleString()}
      </td>
    </tr>
  );
}

export default function App() {
  const [reviews, setReviews] = useState([]);

  useEffect(() => {
    fetch("/api/reviews")
      .then((r) => r.json())
      .then(setReviews)
      .catch((err) => console.error("Fetch error:", err));
  }, []);

  return (
    <div
      style={{
        padding: 20,
        fontFamily: "Inter, system-ui, sans-serif",
        maxWidth: 900,
        margin: "0 auto",
      }}
    >
      <h1>WhatsApp Product Reviews</h1>

      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr
            style={{
              textAlign: "left",
              borderBottom: "2px solid #eee",
            }}
          >
            <th style={{ padding: 8 }}>Name</th>
            <th style={{ padding: 8 }}>Product</th>
            <th style={{ padding: 8 }}>Review</th>
            <th style={{ padding: 8 }}>Timestamp</th>
          </tr>
        </thead>

        <tbody>
          {reviews.map((r) => (
            <Row key={r.id} r={r} />
          ))}
        </tbody>
      </table>

      {reviews.length === 0 && <p>No reviews yet.</p>}
    </div>
  );
}

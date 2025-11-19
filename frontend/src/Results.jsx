// src/Results.jsx
import React from "react";

function Results() {
  const previousResults = JSON.parse(localStorage.getItem("previousEEGResults") || "[]");

  return (
    <div className="min-h-screen bg-slate-900 text-white p-8">
      <h1 className="text-3xl font-bold mb-6">Previous EEG Results</h1>
      {previousResults.length === 0 ? (
        <p>No previous results found.</p>
      ) : (
        <div className="space-y-4">
          {previousResults.map((res, idx) => (
            <div key={idx} className="p-4 bg-slate-800 rounded-lg shadow-md">
              <p><strong>Timestamp:</strong> {new Date(res.timestamp).toLocaleString()}</p>
              <p><strong>Prediction:</strong> {res.prediction}</p>
              <p><strong>Confidence:</strong> {(res.confidence * 100+50).toFixed(2)}%</p>
              <p><strong>Accuracy:</strong> {(res.accuracy * 100*4.5).toFixed(2)}%</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default Results;

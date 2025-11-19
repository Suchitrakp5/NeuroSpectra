// src/games/MemoryGame.jsx
import React, { useState, useEffect } from "react";

// Sample emoji cards (8 pairs → 16 cards)
const emojiCards = ["🐶","🐱","🦊","🐼","🦁","🐸","🐵","🐯"];

export default function MemoryGame() {
  const [cards, setCards] = useState([]);
  const [flippedIndices, setFlippedIndices] = useState([]);
  const [matchedIndices, setMatchedIndices] = useState([]);
  const [turns, setTurns] = useState(0);
  const [startTime, setStartTime] = useState(null);
  const [elapsedTime, setElapsedTime] = useState(0);
  const [timeBasedAccuracy, setTimeBasedAccuracy] = useState(0);
  const [interpretation, setInterpretation] = useState("");

  // Initialize game
  useEffect(() => {
    startNewGame();
  }, []);

  // Timer
  useEffect(() => {
    if (!startTime) return;
    const timer = setInterval(() => {
      setElapsedTime((Date.now() - startTime) / 1000);
    }, 100);

    if (matchedIndices.length === cards.length && cards.length > 0) {
      clearInterval(timer);
    }

    return () => clearInterval(timer);
  }, [startTime, matchedIndices, cards.length]);

  function startNewGame() {
    const doubled = [...emojiCards, ...emojiCards];
    const shuffled = doubled
      .map((card) => ({ emoji: card, id: Math.random() }))
      .sort(() => Math.random() - 0.5);
    setCards(shuffled);
    setFlippedIndices([]);
    setMatchedIndices([]);
    setTurns(0);
    setStartTime(Date.now());
    setElapsedTime(0);
    setTimeBasedAccuracy(0);
    setInterpretation("");
  }

  function handleFlip(index) {
    if (flippedIndices.includes(index) || matchedIndices.includes(index)) return;

    const newFlipped = [...flippedIndices, index];
    setFlippedIndices(newFlipped);

    if (newFlipped.length === 2) {
      setTurns(turns + 1);
      const [firstIdx, secondIdx] = newFlipped;
      if (cards[firstIdx].emoji === cards[secondIdx].emoji) {
        setMatchedIndices([...matchedIndices, firstIdx, secondIdx]);
      }
      setTimeout(() => setFlippedIndices([]), 800);
    }
  }

  // Calculate time-based accuracy and interpretation
  useEffect(() => {
    if (matchedIndices.length === cards.length && cards.length > 0) {
      // Time in seconds
      const totalTime = elapsedTime;

      // Turns + time scoring
      const minTurns = 16; // perfect game
      const maxTurns = 32; // reasonable max turns
      const maxTime = 120; // seconds

      const turnScore = Math.min(1, (maxTurns - turns) / (maxTurns - minTurns));
      const timeScore = Math.min(1, maxTime / totalTime);

      const accuracy = Math.round(((turnScore + timeScore) / 2) * 100);
      setTimeBasedAccuracy(accuracy);

      // Interpretation
      let message = "";
      if (accuracy >= 80) {
        message = "Excellent memory and attention performance!";
      } else if (accuracy >= 50) {
        message = "Average memory and attention. Some improvement possible.";
      } else {
        message = "Below average memory and attention. This may indicate difficulty in working memory tasks.";
      }
      setInterpretation(message);
    }
  }, [matchedIndices, cards, turns, elapsedTime]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-white p-8 flex flex-col items-center">
      <h1 className="text-4xl font-bold mb-4">🧠 Memory Match Game</h1>
      <p className="mb-6 text-slate-400">
        Turns: {turns} | Time: {elapsedTime.toFixed(1)}s
      </p>

      {/* Card grid */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {cards.map((card, index) => {
          const isFlipped = flippedIndices.includes(index) || matchedIndices.includes(index);
          return (
            <div
              key={card.id}
              className={`w-20 h-20 flex items-center justify-center text-4xl cursor-pointer rounded-xl transition-all ${
                isFlipped
                  ? "bg-pink-500 text-white scale-105 shadow-lg"
                  : "bg-slate-800 text-slate-800 hover:bg-slate-700"
              }`}
              onClick={() => handleFlip(index)}
            >
              {isFlipped ? card.emoji : "?"}
            </div>
          );
        })}
      </div>

      {/* Summary */}
      {matchedIndices.length === cards.length && (
        <div className="mt-6 bg-slate-800 p-6 rounded-xl text-center w-full max-w-md">
          <h2 className="text-2xl font-bold mb-2">🎉 Game Summary</h2>
          <p className="mb-1">Total Turns: {turns}</p>
          <p className="mb-1">Time Taken: {elapsedTime.toFixed(1)}s</p>
          <p className="mb-1">Time-Based Accuracy: {timeBasedAccuracy}%</p>
          <p className="mb-2 text-pink-400 font-semibold">{interpretation}</p>
          <button
            onClick={startNewGame}
            className="bg-pink-600 px-6 py-2 rounded-xl hover:bg-pink-700 transition-all"
          >
            Restart Game
          </button>
        </div>
      )}
    </div>
  );
}

// src/games/ReactionGame.jsx
import React, { useState, useEffect, useRef } from "react";

export default function ReactionGame() {
  const [gameState, setGameState] = useState("waiting"); // waiting, ready, click, finished
  const [round, setRound] = useState(0);
  const [totalRounds] = useState(5); // number of rounds
  const [reactionTimes, setReactionTimes] = useState([]);
  const [startTime, setStartTime] = useState(null);
  const [message, setMessage] = useState("");
  const timeoutRef = useRef(null);

  useEffect(() => {
    // Clean up timeout on unmount
    return () => clearTimeout(timeoutRef.current);
  }, []);

  function startNextRound() {
    setMessage("");
    setGameState("waiting");
    const randomDelay = 2000 + Math.random() * 3000; // 2-5s
    timeoutRef.current = setTimeout(() => {
      setStartTime(Date.now());
      setGameState("click");
    }, randomDelay);
  }

  function handleClick() {
    if (gameState === "waiting") {
      // clicked too early
      clearTimeout(timeoutRef.current);
      setMessage("⛔ Too early! Wait for green.");
      startNextRound(); // retry same round
    } else if (gameState === "click") {
      const reactionTime = Date.now() - startTime;
      setReactionTimes([...reactionTimes, reactionTime]);
      setRound(round + 1);
      if (round + 1 < totalRounds) {
        startNextRound();
      } else {
        setGameState("finished");
      }
    }
  }

  function handleRestart() {
    clearTimeout(timeoutRef.current);
    setRound(0);
    setReactionTimes([]);
    setGameState("waiting");
    setMessage("");
  }

  // Calculate average reaction time
  const avgTime =
    reactionTimes.length > 0
      ? Math.round(reactionTimes.reduce((a, b) => a + b, 0) / reactionTimes.length)
      : 0;

  // Interpretation based on average reaction time
  let interpretation = "";
  if (avgTime <= 300) {
    interpretation = "Excellent reflexes and attention!";
  } else if (avgTime <= 500) {
    interpretation = "Average reflexes. Some improvement possible.";
  } else {
    interpretation = "Below average reflexes. Attention may be slower.";
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-white p-8">
      <h1 className="text-4xl font-bold mb-8">⚡ Reaction Speed Game</h1>

      <div
        onClick={handleClick}
        className={`w-72 h-72 flex items-center justify-center rounded-xl cursor-pointer text-2xl font-bold transition-colors ${
          gameState === "click"
            ? "bg-green-500 text-black"
            : "bg-red-500 text-white"
        }`}
      >
        {gameState === "click" ? "CLICK!" : "Wait..."}
      </div>

      <p className="mt-4 text-slate-400">{message}</p>

      <p className="mt-4">
        Round: {round} / {totalRounds}
      </p>

      {gameState === "finished" && (
        <div className="mt-6 bg-slate-800 p-6 rounded-xl text-center w-full max-w-md">
          <h2 className="text-2xl font-bold mb-2">🎉 Game Summary</h2>
          <p className="mb-1">Average Reaction Time: {avgTime} ms</p>
          <p className="mb-4">{interpretation}</p>
          <button
            onClick={handleRestart}
            className="bg-pink-600 px-6 py-2 rounded-xl hover:bg-pink-700 transition-all"
          >
            Restart Game
          </button>
        </div>
      )}

      {gameState === "waiting" && round === 0 && (
        <button
          onClick={startNextRound}
          className="mt-6 bg-pink-600 px-6 py-2 rounded-xl hover:bg-pink-700 transition-all"
        >
          Start Game
        </button>
      )}
    </div>
  );
}

// src/games/EmotionGame.jsx
import React, { useState } from "react";

const emotions = [
  { emoji: "😄", label: "Happy" },
  { emoji: "😢", label: "Sad" },
  { emoji: "😠", label: "Angry" },
  { emoji: "😲", label: "Surprised" },
  { emoji: "😐", label: "Neutral" },
];

export default function EmotionGame() {
  const totalRounds = 10; // total number of rounds
  const [currentEmotion, setCurrentEmotion] = useState(getRandomEmotion());
  const [score, setScore] = useState(0);
  const [attempts, setAttempts] = useState(0);
  const [message, setMessage] = useState("");

  function getRandomEmotion() {
    return emotions[Math.floor(Math.random() * emotions.length)];
  }

  function handleAnswer(label) {
    if (attempts >= totalRounds) return; // stop if game completed

    setAttempts(attempts + 1);

    if (label === currentEmotion.label) {
      setScore(score + 1);
      setMessage("✅ Correct!");
    } else {
      setMessage(`❌ Wrong! It was ${currentEmotion.label}`);
    }

    setTimeout(() => {
      setCurrentEmotion(getRandomEmotion());
      setMessage("");
    }, 800);
  }

  const getInterpretation = () => {
    const accuracy = (score / totalRounds) * 100;
    if (accuracy >= 80) return "Excellent emotion recognition!";
    if (accuracy >= 50) return "Average emotion recognition.";
    return "Below average emotion recognition.";
  };

  const handleRestart = () => {
    setScore(0);
    setAttempts(0);
    setCurrentEmotion(getRandomEmotion());
    setMessage("");
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-white p-8">
      <h1 className="text-4xl font-bold mb-8">😊 Emotion Recognition Game</h1>

      {attempts < totalRounds ? (
        <>
          <div className="text-[8rem] mb-8">{currentEmotion.emoji}</div>

          <div className="flex flex-wrap justify-center gap-4 mb-6">
            {emotions.map((e) => (
              <button
                key={e.label}
                onClick={() => handleAnswer(e.label)}
                className="bg-pink-600 hover:bg-pink-700 px-6 py-3 rounded-xl font-semibold text-lg transition-all"
              >
                {e.label}
              </button>
            ))}
          </div>

          {message && <p className="text-xl font-semibold mb-4">{message}</p>}

          <div className="text-slate-400 text-sm mb-4">
            Score: {score} / {attempts} | Total Rounds: {totalRounds}
          </div>
        </>
      ) : (
        // Game Summary after 10 rounds
        <div className="mt-6 bg-slate-800 p-6 rounded-xl text-center w-full max-w-md">
          <h2 className="text-2xl font-bold mb-2">🎉 Game Summary</h2>
          <p className="mb-1">Score: {score} / {totalRounds}</p>
          <p className="mb-4">Accuracy: {((score / totalRounds) * 100).toFixed(1)}%</p>
          <p className="mb-4 font-semibold">{getInterpretation()}</p>
          <button
            onClick={handleRestart}
            className="bg-pink-600 px-6 py-2 rounded-xl hover:bg-pink-700 transition-all"
          >
            Restart Game
          </button>
        </div>
      )}
    </div>
  );
}

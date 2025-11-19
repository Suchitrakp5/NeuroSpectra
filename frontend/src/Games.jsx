import React from "react";
import { useNavigate } from "react-router-dom";

const Games = () => {
  const navigate = useNavigate();

  const games = [
    { name: "Memory Match", path: "/games/memory", description: "Test your short-term memory" },
    { name: "Reaction Speed", path: "/games/reaction", description: "Measure your reflex speed" },
    { name: "Emotion Recognition", path: "/games/emotion", description: "Identify facial emotions" },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-white p-8">
      <h1 className="text-4xl font-bold text-center mb-12">Interactive Games</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
        {games.map((game) => (
          <div
            key={game.name}
            className="bg-slate-800 border border-slate-700 rounded-2xl p-6 text-center hover:scale-105 transition-transform cursor-pointer hover:border-pink-500/50"
          >
            <h2 className="text-2xl font-semibold mb-3">{game.name}</h2>
            <p className="text-slate-400 mb-6">{game.description}</p>
            <button
              onClick={() => navigate(game.path)}
              className="bg-pink-600 px-6 py-2 rounded-xl hover:bg-pink-700 transition-all"
            >
              Start
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Games;

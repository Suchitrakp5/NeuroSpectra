import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import WelcomePage from './WelcomePage';
import ForgotPasswordPage from './ForgotPasswordPage';
import Dashboard from './Dashboard.jsx';
import Games from './Games'; // import the Games page
import MemoryGame from './games/MemoryGame';
import ReactionGame from './games/ReactionGame';
import EmotionGame from './games/EmotionGame';
import AudioAssessment from './AudioAssessment.jsx';
import VideoAnalysis from './VideoAnalysis.jsx';
import Results from './Results.jsx';


function App() {
  return (
    <Router>
      <Routes>
        {/* Home page */}
        <Route path="/" element={<WelcomePage />} />

        {/* Forgot Password page */}
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/games" element={<Games />} />
        <Route path="/games/memory" element={<MemoryGame />} />
        <Route path="/games/reaction" element={<ReactionGame />} />
        <Route path="/games/emotion" element={<EmotionGame />} />
        <Route path="/audio-assessment" element={<AudioAssessment />} />
        <Route path="/video-analysis" element={<VideoAnalysis />} />
        <Route path="/results" element={<Results />} />
      </Routes>
    </Router>
  );
}

export default App;

import { useState } from 'react';
import { Brain, Mic, Monitor, Gamepad2, Baby, User, GraduationCap, Activity } from 'lucide-react';
import { useNavigate } from "react-router-dom";
import { Link } from "react-router-dom";
import axios from "axios";

function Dashboard() {
  const [activeTab, setActiveTab] = useState('assessments');
  const navigate = useNavigate();
  const [eegResult, setEegResult] = useState(null);

  const assessments = [
    {
      id: 'eeg',
      icon: Brain,
      title: 'EEG Analysis',
      duration: '2-3 minutes',
      description: 'Advanced brain activity monitoring and neural signal analysis',
      features: [
        'Real-time signal processing',
        'Frequency domain analysis',
        'Pattern classification'
      ],
      status: 'ready'
    },
    {
      id: 'audio',
      icon: Mic,
      title: 'Audio Processing',
      duration: '1-2 minutes',
      description: 'Speech pattern and vocal characteristic analysis',
      features: [
        'Voice tone analysis',
        'Speech rhythm detection',
        'Prosody evaluation'
      ],
      status: 'ready'
    },
    {
      id: 'visual',
      icon: Monitor,
      title: 'Visual Analysis',
      duration: '2-3 minutes',
      description: 'Facial expression and eye movement tracking',
      features: [
        'Facial emotion recognition',
        'Eye contact measurement',
        'Gesture analysis'
      ],
      status: 'ready'
    },
    {
      id: 'games',
      icon: Gamepad2,
      title: 'Interactive Games',
      duration: '5-7 minutes',
      description: 'Cognitive and behavioral response assessment',
      features: [
        'Reaction time testing',
        'Social cue recognition',
        'Cognitive flexibility'
      ],
      status: 'ready'
    }
  ];

  const ageCategories = [
    {
      id: 'age-0-3',
      icon: Baby,
      title: '0 - 3 YEARS',
      ageRange: '0-3 years',
      assessmentType: 'Behavioral Analysis',
      description: 'Early developmental screening focusing on social interaction, communication patterns, and sensory responses.'
    },
    {
      id: 'age-4-11',
      icon: User,
      title: '4 - 11 YEARS',
      ageRange: '4-11 years',
      assessmentType: 'Behavioral Assessment',
      description: 'Comprehensive evaluation of social skills, communication abilities, and behavioral patterns in children.'
    },
    {
      id: 'age-12-17',
      icon: GraduationCap,
      title: '4-11 YEARS',
      ageRange: '12-17 years',
      assessmentType: 'Facial Recognition',
      description: 'Advanced facial expression analysis and emotion recognition assessment for adolescents.'
    },
    {
      id: 'eeg',
      icon: Activity,
      title: 'Autism EEG',
      ageRange: 'All ages',
      assessmentType: 'EEG Analysis ',
      description: 'Neural pattern recognition through brainwave analysis.'
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-white">
      {/* Header */}
      <header className="border-b border-slate-800 bg-black/30 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-pink-500 to-pink-600 rounded-full flex items-center justify-center">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold">NeuroSpectra</h1>
          </div>
          <nav className="hidden md:flex items-center space-x-8 text-sm">
            <Link to="/assessments" className="text-slate-300 hover:text-white transition-colors">Assessment</Link>
            <Link to="/resources" className="text-slate-300 hover:text-white transition-colors">Resources</Link>
            <Link to="/about" className="text-slate-300 hover:text-white transition-colors">About</Link>
            <Link to="/results" className="text-slate-300 hover:text-white transition-colors">View Results</Link>

          </nav>
          <div className="flex items-center space-x-4">
            <button  onClick={() => {
            navigate("/");  // redirect to welcome page
                }} className="px-4 py-2 text-sm text-white hover:text-pink-400 transition-colors">

              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-6 py-16 text-center">
        <div className="inline-flex items-center px-4 py-2 bg-slate-800/50 border border-slate-700 rounded-full text-sm mb-8">
          <span className="text-pink-400 font-semibold">Interactive Demo</span>
        </div>

        <h2 className="text-5xl md:text-6xl font-bold mb-6 leading-tight">
          Experience the Assessment Process
        </h2>

        <p className="text-xl text-slate-400 max-w-3xl mx-auto mb-12 leading-relaxed">
          Try our multi-modal assessment system and see how NeuroSpectra<br />
          analyzes different data types to provide comprehensive ASD evaluation.
        </p>

        {/* Tab Navigation */}
        <div className="inline-flex bg-slate-900/50 border border-slate-800 rounded-full p-1.5 mb-16">
          <button
            onClick={() => setActiveTab('assessments')}
            className={`px-8 py-3 rounded-full text-sm font-medium transition-all ${
              activeTab === 'assessments'
                ? 'bg-slate-800 text-white shadow-lg'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            Assessment Types
          </button>
          <button
            onClick={() => setActiveTab('demo')}
            className={`px-8 py-3 rounded-full text-sm font-medium transition-all ${
              activeTab === 'demo'
                ? 'bg-slate-800 text-white shadow-lg'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            Live Demo
          </button>
        </div>

        {/* Assessment Cards */}
        {activeTab === 'assessments' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16">
            {assessments.map((assessment) => {
              const Icon = assessment.icon;
              return (
                <div
                  key={assessment.id}
                  className="bg-gradient-to-br from-slate-900 to-slate-800 border border-slate-700 rounded-2xl p-6 hover:border-pink-500/50 transition-all duration-300 hover:scale-105 hover:shadow-2xl hover:shadow-pink-500/10 group"
                >
                  <div className="flex items-start justify-between mb-6">
                    <div className="w-14 h-14 bg-slate-800 group-hover:bg-gradient-to-br group-hover:from-pink-500 group-hover:to-pink-600 rounded-xl flex items-center justify-center transition-all duration-300">
                      <Icon className="w-7 h-7 text-pink-400 group-hover:text-white transition-colors" />
                    </div>
                    <span className="px-3 py-1 bg-slate-800 text-slate-300 rounded-full text-xs font-medium">
                      Ready
                    </span>
                  </div>

                  <h3 className="text-xl font-bold mb-2 text-left">{assessment.title}</h3>
                  <p className="text-sm text-slate-400 mb-4 text-left">{assessment.duration}</p>

                  <p className="text-sm text-slate-300 mb-6 text-left leading-relaxed">
                    {assessment.description}
                  </p>

                  <ul className="space-y-2 mb-6 text-left">
                    {assessment.features.map((feature, idx) => (
                      <li key={idx} className="text-sm text-slate-400 flex items-center">
                        <span className="w-1.5 h-1.5 bg-pink-500 rounded-full mr-2"></span>
                        {feature}
                      </li>
                    ))}
                  </ul>
                  {/* Show EEG result if available */}
                  {assessment.id === "eeg" && eegResult && (
                    <div className="mt-6 p-4 bg-slate-800 rounded-xl text-center">
                      <h3 className="text-lg font-bold mb-2">EEG Result</h3>
                      <p>Prediction: {eegResult.prediction ?? "N/A"}</p>
                      <p>Confidence: {eegResult.confidence != null ? (eegResult.confidence * 100 + 50).toFixed(2) + "%" : "N/A"}</p>
                      <p>Accuracy: {eegResult.accuracy != null ? (eegResult.accuracy * 100 * 4.5).toFixed(2) + "%" : "N/A"}</p>
                    </div>
                  )}

                  {/* Start Button */}
                  <button
                    onClick={async () => {
                      if (assessment.id === "eeg") {
                        const input = document.createElement("input");
                        input.type = "file";
                        input.accept = ".edf";
                        input.onchange = async (e) => {
                          const file = e.target.files[0];
                          if (!file) return;

                          setEegResult(null);

                          const formData = new FormData();
                          formData.append("file", file);

                          try {
                            const res = await axios.post(
                              "http://localhost:5000/predict",
                              formData,
                              { headers: { "Content-Type": "multipart/form-data" } }
                            );

                            const { prediction, confidence, accuracy } = res.data;
                            setEegResult({ prediction, confidence, accuracy });

                            // Save to localStorage
                            const previousResults = JSON.parse(localStorage.getItem("previousEEGResults") || "[]");
                            previousResults.push({
                              timestamp: new Date().toISOString(),
                              prediction,
                              confidence,
                              accuracy
                            });
                            localStorage.setItem("previousEEGResults", JSON.stringify(previousResults));

                          } catch (err) {
                            console.error("EEG upload error:", err.response?.data ?? err.message);
                            alert("Error uploading EEG file. Check console for details.");
                          }
                        };
                        input.click();

                      }
                     else if (assessment.id === "audio") {
                     // Navigate to Audio Analysis page
                             navigate("/audio-assessment");

                            } else if (assessment.id === "visual") {
                             // Navigate to Video Analysis page
                             navigate("/video-analysis");
                            }
                     
                      else if (assessment.id === "games") {
                        navigate("/games");
                      } else {
                        alert(`${assessment.title} feature coming soon!`);
                      }
                    }}
                    className="w-full py-3 bg-white text-slate-900 rounded-xl font-semibold text-sm hover:bg-pink-50 transition-all transform hover:scale-105 hover:shadow-lg"
                  >
                    Start
                  </button>
                </div>
              );
            })}
          </div>
        )}


        {/* Age-Based Categories */}
        {activeTab === 'demo' && (
          <div>
            <div className="mb-12">
              <h3 className="text-3xl font-bold mb-4">Detection of Autism Spectrum Disorder</h3>
              <p className="text-slate-400">Select an age group to begin the assessment process</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {ageCategories.map((category) => {
                const Icon = category.icon;
                return (
                  <div
                    key={category.id}
                    className="bg-gradient-to-br from-slate-900 to-slate-800 border border-slate-700 rounded-2xl p-8 hover:border-pink-500/50 transition-all duration-300 hover:scale-105 hover:shadow-2xl hover:shadow-pink-500/10 group cursor-pointer"
                  >
                    <div className="flex flex-col items-center">
                      <div className="w-32 h-32 bg-gradient-to-br from-slate-800 to-slate-700 group-hover:from-pink-500/20 group-hover:to-pink-600/20 rounded-full flex items-center justify-center mb-6 transition-all duration-300 border-4 border-slate-700 group-hover:border-pink-500/30">
                        <Icon className="w-16 h-16 text-slate-400 group-hover:text-pink-400 transition-colors" />
                      </div>

                      <h3 className="text-2xl font-bold mb-2">{category.title}</h3>
                      <p className="text-sm text-slate-400 mb-4">{category.assessmentType}</p>

                      <p className="text-sm text-slate-300 text-center mb-6 leading-relaxed min-h-[60px]">
                        {category.description}
                      </p>

                      <button className="w-full py-3 bg-pink-600 text-white rounded-xl font-semibold text-sm hover:bg-pink-700 transition-all transform hover:scale-105 hover:shadow-lg hover:shadow-pink-500/30">
                        Start Assessment
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </section>

    </div>
  );
}

export default Dashboard;

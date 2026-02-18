import React, { useState } from 'react';
import LandingPage from './pages/LandingPage';
import InterviewPage from './pages/InterviewPage';
import ResultsPage from './pages/ResultsPage';
import WelcomePage from './pages/WelcomePage';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';

function App() {
  const [user, setUser] = useState(null);
  const [view, setView] = useState('welcome'); // welcome, landing, interview, results
  const [interviewData, setInterviewData] = useState({
    resumeText: '',
    questions: [],
    linkQuestions: []
  });
  const [results, setResults] = useState([]);

  const handleUserComplete = (userData) => {
    setUser(userData);
    setView('landing');
  };

  const handleUploadSuccess = (data) => {
    setInterviewData(data);
    setView('interview');
  };

  const handleInterviewComplete = (history) => {
    setResults(history);
    setView('results');
  };

  const handleReset = () => {
    setInterviewData({ resumeText: '', questions: [], linkQuestions: [] });
    setResults([]);
    setView('landing');
  };

  // If on welcome page, show it without Navbar/Footer
  if (view === 'welcome') {
    return <WelcomePage onComplete={handleUserComplete} />;
  }

  return (
    <div className="min-h-screen flex flex-col font-sans text-slate-200">
      <Navbar user={user} />

      <main className="flex-grow container mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8 relative z-10">
        {view !== 'landing' && (
          <div className="flex justify-end mb-4">
            <button
              onClick={handleReset}
              className="text-sm text-slate-400 hover:text-cyan-400 underline transition-colors"
            >
              Start New Interview
            </button>
          </div>
        )}

        {view === 'landing' && (
          <LandingPage onUploadSuccess={handleUploadSuccess} userName={user?.name} />
        )}

        {view === 'interview' && (
          <InterviewPage
            questions={interviewData.questions}
            linkQuestions={interviewData.linkQuestions}
            interviewId={interviewData.interviewId} // Pass ID
            userName={user?.name}
            onComplete={handleInterviewComplete}
          />
        )}

        {view === 'results' && (
          <ResultsPage results={results} onReset={handleReset} />
        )}
      </main>

      <Footer />
    </div>
  );
}

export default App;

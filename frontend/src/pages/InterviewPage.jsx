import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, ArrowRight, CheckCircle, AlertTriangle, XCircle, Mic, Sparkles, BrainCircuit, Volume2, User, Play, Square } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { cn } from '../lib/utils';
import axios from 'axios';

const InterviewPage = ({ questions, linkQuestions, onComplete, userName, interviewId }) => {
    // 1. Hardcode "Tell me about yourself" as the first question
    // 2. Then follow with the generated questions
    // 3. Then link questions
    const allQuestions = ["Tell me about yourself.", ...questions, ...linkQuestions];

    const [currentIndex, setCurrentIndex] = useState(0);
    const [answer, setAnswer] = useState('');
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [currentResult, setCurrentResult] = useState(null);
    const [history, setHistory] = useState([]);

    // Intro State
    const [introStep, setIntroStep] = useState('greeting'); // 'greeting', 'response', 'started'
    const [introResponse, setIntroResponse] = useState('');

    // Voice State
    const [isListening, setIsListening] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);

    // Initial Greeting
    React.useEffect(() => {
        if (introStep === 'greeting') {
            const timeOfDay = new Date().getHours() < 12 ? "Good morning" : new Date().getHours() < 18 ? "Good afternoon" : "Good evening";
            const greeting = `${timeOfDay} ${userName || 'Candidate'}. How was your day?`;
            speakText(greeting);
        }
    }, [introStep]);

    // Speak Question when index changes (only if interview started)
    React.useEffect(() => {
        if (introStep === 'started') {
            const questionText = allQuestions[currentIndex];
            speakText(questionText);
        }
    }, [currentIndex, introStep]);

    const speakText = (text, onEndCallback) => {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.onstart = () => setIsSpeaking(true);
            utterance.onend = () => {
                setIsSpeaking(false);
                if (onEndCallback) onEndCallback();
            };
            window.speechSynthesis.speak(utterance);
        } else {
            if (onEndCallback) onEndCallback();
        }
    };

    // STT: Handle Voice Input
    const startListening = () => {
        if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
            alert("Speech recognition is not supported in this browser. Please use Chrome.");
            return;
        }

        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();

        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';

        recognition.onstart = () => setIsListening(true);

        recognition.onresult = (event) => {
            let finalTranscript = '';
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript + ' ';
                }
            }
            if (finalTranscript) {
                if (introStep !== 'started') {
                    setIntroResponse(prev => prev + finalTranscript);
                } else {
                    setAnswer(prev => prev + finalTranscript);
                }
            }
        };

        recognition.onerror = (event) => {
            console.error("Speech error", event.error);
            setIsListening(false);
        };

        recognition.onend = () => setIsListening(false);

        recognition.start();
        window.recognitionInstance = recognition;
    };

    const stopListening = () => {
        if (window.recognitionInstance) {
            window.recognitionInstance.stop();
            setIsListening(false);

            // Auto-submit logic based on state
            if (introStep !== 'started') {
                handleIntroInteraction();
            } else {
                handleSubmit();
            }
        }
    };

    const toggleListening = () => {
        if (isListening) {
            stopListening();
        } else {
            startListening();
        }
    };

    const handleIntroInteraction = () => {
        setTimeout(() => {
            speakText("That's good to hear. Shall we start the interview?", () => {
                setIntroStep('started');
            });
        }, 500);
    };

    const handleSubmit = async () => {
        if (!answer.trim() && introStep === 'started') return;

        setIsSubmitting(true);

        try {
            const response = await axios.post('http://localhost:8000/api/evaluate_answers', {
                answers: [{ question: allQuestions[currentIndex], answer: answer }],
                interview_id: interviewId // SEND ID
            });

            const result = response.data.per_question[0];
            setCurrentResult(result);
            setHistory(prev => [...prev, result]);

            // Speak the feedback
            if (result.parsed.feedback) {
                speakText(result.parsed.feedback);
            }
        } catch (err) {
            console.error(err);
            setCurrentResult({
                parsed: { overall: 'Error', suggestion: 'Could not evaluate. Please move to next.' }
            });
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleNext = () => {
        setAnswer('');
        setCurrentResult(null);
        if (currentIndex < allQuestions.length - 1) {
            setCurrentIndex(prev => prev + 1);
        } else {
            onComplete(history);
        }
    };

    // Score badge helper...
    const getScoreBadge = (score) => {
        if (score >= 8) return <span className="px-3 py-1 bg-green-500/10 text-green-400 rounded-full text-xs font-bold border border-green-500/20">Strong ({score}/10)</span>
        if (score >= 5) return <span className="px-3 py-1 bg-yellow-500/10 text-yellow-400 rounded-full text-xs font-bold border border-yellow-500/20">Acceptable ({score}/10)</span>
        return <span className="px-3 py-1 bg-red-500/10 text-red-400 rounded-full text-xs font-bold border border-red-500/20">Weak ({score}/10)</span>
    };

    // --- RENDER HELPERS ---

    // 1. INTRO VIEW
    if (introStep !== 'started') {
        return (
            <div className="flex flex-col items-center justify-center min-h-[85vh] text-center space-y-8 animate-fade-in relative z-10">
                <div className="relative">
                    {/* Voice Visualizer */}
                    <div className={cn("w-40 h-40 rounded-full flex items-center justify-center transition-all duration-500 glass-card relative",
                        isSpeaking ? "scale-110 border-cyan-500/50" : "border-white/10"
                    )}>
                        {isSpeaking && (
                            <>
                                <div className="absolute inset-0 rounded-full border-2 border-cyan-400 opacity-50 animate-ping"></div>
                                <div className="absolute inset-0 rounded-full border border-cyan-400 opacity-30 animate-pulse"></div>
                            </>
                        )}

                        <div className={cn("w-28 h-28 rounded-full bg-slate-900 flex items-center justify-center relative overflow-hidden",
                            isSpeaking ? "shadow-[0_0_30px_rgba(34,211,238,0.3)]" : ""
                        )}>
                            <BrainCircuit className={cn("w-12 h-12 transition-colors duration-300", isSpeaking ? "text-cyan-400" : "text-slate-600")} />
                        </div>
                    </div>
                </div>

                <h2 className="text-3xl md:text-5xl font-light text-white tracking-tight">
                    {introResponse ? "Listening..." : "How was your day?"}
                </h2>

                <div className="w-full max-w-xl mx-auto space-y-4">
                    {introResponse && (
                        <motion.div
                            initial={{ opacity: 0, scale: 0.95 }}
                            animate={{ opacity: 1, scale: 1 }}
                            className="bg-white/5 border border-white/10 p-6 rounded-2xl text-lg text-slate-200"
                        >
                            "{introResponse}"
                        </motion.div>
                    )}

                    <Button
                        onClick={toggleListening}
                        className={cn(
                            "rounded-full h-16 w-16 flex items-center justify-center transition-all shadow-lg mx-auto",
                            isListening
                                ? "bg-red-500 hover:bg-red-600 text-white shadow-red-500/30 animate-pulse"
                                : "neon-button"
                        )}
                    >
                        {isListening ? <Square className="w-6 h-6 fill-current" /> : <Mic className="w-6 h-6" />}
                    </Button>
                    <p className="text-slate-500 text-sm">Tap to speak</p>
                </div>
            </div>
        );
    }

    // 2. INTERVIEW VIEW
    return (
        <div className="max-w-5xl mx-auto w-full px-4 py-8 animate-fade-in relative z-10">

            {/* Header / Progress */}
            <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-2">
                    <div className="bg-slate-800 p-2 rounded-lg border border-white/10">
                        <BrainCircuit className="w-5 h-5 text-cyan-400" />
                    </div>
                    <span className="text-sm font-medium text-slate-400">AI Interview In Progress</span>
                </div>
                <div className="flex items-center gap-4">
                    <span className="text-sm text-slate-400">Question {currentIndex + 1} of {allQuestions.length}</span>
                    <div className="w-32 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div
                            className="h-full bg-gradient-to-r from-cyan-400 to-blue-500 transition-all duration-500"
                            style={{ width: `${((currentIndex + 1) / allQuestions.length) * 100}%` }}
                        ></div>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">

                {/* Left Column: Question & Input */}
                <div className="space-y-6">
                    <motion.div
                        key={currentIndex}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="glass-card p-8 rounded-3xl min-h-[300px] flex flex-col justify-between relative overflow-hidden"
                    >
                        {/* Speaking Indicator */}
                        {isSpeaking && (
                            <div className="absolute top-4 right-4 flex gap-1">
                                {[1, 2, 3].map(i => (
                                    <div key={i} className="w-1 bg-cyan-400 rounded-full animate-pulse" style={{ height: '16px', animationDelay: `${i * 0.1}s` }}></div>
                                ))}
                            </div>
                        )}

                        <div className="space-y-4">
                            <h3 className="text-xs font-bold text-cyan-400 uppercase tracking-widest">Current Question</h3>
                            <p className="text-2xl md:text-3xl font-medium text-white leading-tight">
                                {allQuestions[currentIndex]}
                            </p>
                        </div>

                        <div className="mt-8 flex items-center gap-3 text-slate-400 text-sm">
                            <Volume2 className={cn("w-4 h-4", isSpeaking ? "text-cyan-400" : "text-slate-500")} />
                            <span>AI Interviewer is {isSpeaking ? "speaking..." : "waiting for answer"}</span>
                        </div>
                    </motion.div>

                    {/* Input Area */}
                    <div className="relative group">
                        <div className={cn(
                            "glass-card rounded-3xl p-6 transition-all duration-300 border-2",
                            isListening ? "border-cyan-500/50 shadow-[0_0_30px_rgba(6,182,212,0.15)]" : "border-white/5"
                        )}>
                            <div className="flex flex-col gap-4">
                                <div className="flex items-start gap-4">
                                    <div className="mt-1 p-2 rounded-full bg-slate-800 border border-white/5">
                                        <User className="w-5 h-5 text-slate-400" />
                                    </div>
                                    <div className="flex-1 min-h-[80px]">
                                        {isListening ? (
                                            <p className="text-lg text-white animate-pulse">{answer || "Listening..."}</p>
                                        ) : (
                                            <textarea
                                                className="w-full bg-transparent border-none text-white text-lg placeholder:text-slate-600 focus:ring-0 resize-none p-0"
                                                placeholder="Type your answer here or use the microphone..."
                                                value={answer}
                                                onChange={(e) => setAnswer(e.target.value)}
                                                rows={3}
                                            />
                                        )}
                                    </div>
                                </div>

                                <div className="flex items-center justify-between pt-4 border-t border-white/5">
                                    <Button
                                        onClick={toggleListening}
                                        variant="ghost"
                                        className={cn("rounded-full h-10 w-10 p-0 hover:bg-white/10", isListening && "text-red-400 hover:text-red-300 hover:bg-red-500/10")}
                                    >
                                        {isListening ? <Square className="w-5 h-5 fill-current" /> : <Mic className="w-5 h-5" />}
                                    </Button>

                                    <div className="flex items-center gap-3">
                                        <span className="text-xs text-slate-500 hidden sm:block">Press Enter to submit</span>
                                        <Button
                                            onClick={handleSubmit}
                                            disabled={isSubmitting || !answer.trim()}
                                            className="neon-button rounded-xl px-6"
                                        >
                                            {isSubmitting ? "Evaluating..." : "Submit Answer"}
                                        </Button>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Right Column: Feedback */}
                <div className="space-y-6">
                    <AnimatePresence mode="wait">
                        {currentResult ? (
                            <motion.div
                                key="result"
                                initial={{ opacity: 0, scale: 0.95 }}
                                animate={{ opacity: 1, scale: 1 }}
                                exit={{ opacity: 0, scale: 0.9 }}
                                className="glass-card rounded-3xl p-8 border-l-4 border-l-cyan-500"
                            >
                                <div className="flex items-center justify-between mb-6">
                                    <div className="flex items-center gap-3">
                                        <div className="p-2 bg-cyan-500/10 rounded-lg">
                                            <Sparkles className="w-5 h-5 text-cyan-400" />
                                        </div>
                                        <h3 className="text-lg font-semibold text-white">AI Evaluation</h3>
                                    </div>
                                    <div className={cn("text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wide",
                                        currentResult.parsed.overall === 'Strong' ? "bg-green-500/20 text-green-400" :
                                            currentResult.parsed.overall === 'Acceptable' ? "bg-yellow-500/20 text-yellow-400" :
                                                "bg-red-500/20 text-red-400"
                                    )}>
                                        {currentResult.parsed.overall} Answer
                                    </div>
                                </div>

                                <div className="space-y-6">
                                    <div className="bg-slate-950/50 rounded-xl p-4 border border-white/5">
                                        <p className="text-slate-300 italic text-lg leading-relaxed">
                                            "{currentResult.parsed.feedback}"
                                        </p>
                                    </div>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="bg-white/5 p-4 rounded-xl border border-white/5">
                                            <div className="text-xs text-slate-500 mb-1">Clarity</div>
                                            <div className="flex justify-between items-end">
                                                <span className="text-2xl font-bold text-white">{currentResult.parsed.clarity}/10</span>
                                                <div className="w-16 h-1 bg-slate-800 rounded-full overflow-hidden mb-1">
                                                    <div className="h-full bg-cyan-400" style={{ width: `${currentResult.parsed.clarity * 10}%` }}></div>
                                                </div>
                                            </div>
                                        </div>
                                        <div className="bg-white/5 p-4 rounded-xl border border-white/5">
                                            <div className="text-xs text-slate-500 mb-1">Specificity</div>
                                            <div className="flex justify-between items-end">
                                                <span className="text-2xl font-bold text-white">{currentResult.parsed.specificity}/10</span>
                                                <div className="w-16 h-1 bg-slate-800 rounded-full overflow-hidden mb-1">
                                                    <div className="h-full bg-purple-400" style={{ width: `${currentResult.parsed.specificity * 10}%` }}></div>
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    <div className="pt-4 border-t border-white/10">
                                        <div className="flex items-start gap-3">
                                            <AlertTriangle className="w-5 h-5 text-yellow-400 shrink-0 mt-0.5" />
                                            <div>
                                                <span className="text-sm font-semibold text-white block mb-1">Improvement Suggestion</span>
                                                <p className="text-sm text-slate-400">{currentResult.parsed.suggestion}</p>
                                            </div>
                                        </div>
                                    </div>

                                    <Button onClick={handleNext} className="w-full neon-button h-12 rounded-xl text-base font-semibold">
                                        Next Question <ArrowRight className="ml-2 w-4 h-4" />
                                    </Button>
                                </div>
                            </motion.div>
                        ) : (
                            <motion.div
                                key="waiting"
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="glass-card rounded-3xl p-8 border border-white/5 flex flex-col items-center justify-center min-h-[300px] text-center space-y-4"
                            >
                                <div className="w-16 h-16 rounded-full bg-white/5 flex items-center justify-center animate-pulse">
                                    <BrainCircuit className="w-8 h-8 text-slate-600" />
                                </div>
                                <h3 className="text-lg font-medium text-slate-400">Waiting for response...</h3>
                                <p className="text-sm text-slate-600 max-w-xs">
                                    The AI is listening and analyzing your answer in real-time.
                                </p>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </div>
        </div>
    );
};

export default InterviewPage;

import React, { useState } from 'react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { ArrowRight, Sparkles, BrainCircuit } from 'lucide-react';
import { motion } from 'framer-motion';

const WelcomePage = ({ onComplete }) => {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!name.trim() || !email.trim()) {
            setError('Please fill in all fields.');
            return;
        }
        if (!email.includes('@')) {
            setError('Please enter a valid email address.');
            return;
        }
        onComplete({ name, email });
    };

    return (
        <div className="min-h-screen flex items-center justify-center relative overflow-hidden bg-slate-950 p-6">

            {/* Animated Background Orbs */}
            <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
                <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-purple-600/20 rounded-full blur-[120px] animate-pulse-slow"></div>
                <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-blue-600/20 rounded-full blur-[120px] animate-pulse-slow delay-1000"></div>
            </div>

            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.8 }}
                className="z-10 w-full max-w-md"
            >
                <div className="glass-card rounded-3xl p-8 md:p-10 border border-white/10 backdrop-blur-xl relative overflow-hidden">

                    {/* Decorator Line */}
                    <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500"></div>

                    <div className="text-center mb-10">
                        <div className="inline-flex items-center justify-center p-4 bg-white/5 rounded-2xl mb-6 ring-1 ring-white/10 shadow-lg backdrop-blur-md animate-float">
                            <BrainCircuit className="h-10 w-10 text-cyan-400" />
                        </div>
                        <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-white mb-3">
                            AI <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500">Interviewer</span>
                        </h1>
                        <p className="text-slate-400 text-lg leading-relaxed">
                            Master your interview skills with real-time AI feedback.
                        </p>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-6">
                        <div className="space-y-5">
                            <div className="space-y-2 text-left">
                                <label htmlFor="name" className="text-xs font-semibold text-slate-300 uppercase tracking-wider ml-1">Full Name</label>
                                <Input
                                    id="name"
                                    placeholder="Enter your name"
                                    value={name}
                                    onChange={(e) => setName(e.target.value)}
                                    className="h-14 px-4 rounded-xl glass-input text-lg"
                                />
                            </div>
                            <div className="space-y-2 text-left">
                                <label htmlFor="email" className="text-xs font-semibold text-slate-300 uppercase tracking-wider ml-1">Email Address</label>
                                <Input
                                    id="email"
                                    type="email"
                                    placeholder="name@example.com"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    className="h-14 px-4 rounded-xl glass-input text-lg"
                                />
                            </div>
                        </div>

                        {error && (
                            <motion.div
                                initial={{ opacity: 0, height: 0 }}
                                animate={{ opacity: 1, height: 'auto' }}
                                className="flex items-center gap-2 text-sm text-red-400 bg-red-500/10 p-3 rounded-lg border border-red-500/20"
                            >
                                <span className="h-1.5 w-1.5 rounded-full bg-red-500 flex-shrink-0"></span>
                                {error}
                            </motion.div>
                        )}

                        <Button
                            type="submit"
                            className="w-full neon-button h-14 rounded-xl font-bold tracking-wide text-lg mt-4"
                        >
                            Start Journey <ArrowRight className="ml-2 h-5 w-5" />
                        </Button>
                    </form>

                    <p className="text-center text-xs text-slate-500 mt-8">
                        Powered by Advanced AI • Simulated Environment
                    </p>
                </div>
            </motion.div>
        </div>
    );
};

export default WelcomePage;

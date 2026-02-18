import React from 'react';
import { motion } from 'framer-motion';
import { Award, RefreshCw, ChevronDown, ChevronUp, CheckCircle, AlertTriangle, Sparkles, TrendingUp, Target, BrainCircuit } from 'lucide-react';
import { Button } from '../components/ui/button';
import { cn } from '../lib/utils';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';

const ResultsPage = ({ results, onReset }) => {
    // Calculate averages
    const total = results.length;
    const avgCorrectness = (results.reduce((acc, r) => acc + (r.parsed.correctness || 0), 0) / total).toFixed(1);
    const avgSpecificity = (results.reduce((acc, r) => acc + (r.parsed.specificity || 0), 0) / total).toFixed(1);

    // Derived overall status
    const overallScore = (parseFloat(avgCorrectness) + parseFloat(avgSpecificity)) / 2;
    const status = overallScore >= 8 ? 'Excellent' : overallScore >= 5 ? 'Good' : 'Needs Work';

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.1
            }
        }
    };

    const itemVariants = {
        hidden: { y: 20, opacity: 0 },
        visible: { y: 0, opacity: 1 }
    };

    return (
        <motion.div
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="max-w-5xl mx-auto py-12 px-4 space-y-12 relative z-10"
        >
            <div className="text-center space-y-4">
                <motion.div
                    initial={{ scale: 0, rotate: -180 }}
                    animate={{ scale: 1, rotate: 0 }}
                    transition={{ type: "spring", stiffness: 260, damping: 20 }}
                    className="inline-flex p-6 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-600 shadow-[0_0_40px_rgba(6,182,212,0.4)] mb-2"
                >
                    <Award className="h-12 w-12 text-white" />
                </motion.div>
                <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-white">Interview Complete</h1>
                <p className="text-xl text-slate-400">Here's a breakdown of your performance</p>
            </div>

            <motion.div variants={itemVariants} className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="glass-card rounded-3xl p-8 relative overflow-hidden border-t-4 border-t-cyan-400 group hover:bg-white/10 transition-colors">
                    <div className="absolute top-0 right-0 p-3 opacity-10 group-hover:opacity-20 transition-opacity">
                        <Award className="w-24 h-24 text-cyan-400" />
                    </div>
                    <div className="flex flex-col items-center justify-center text-center h-full space-y-2 relative z-10">
                        <span className="text-cyan-400 font-bold tracking-widest uppercase text-xs">Overall Rating</span>
                        <span className={cn(
                            "text-4xl md:text-5xl font-bold",
                            status === 'Excellent' ? "text-green-400 drop-shadow-[0_0_10px_rgba(74,222,128,0.5)]" :
                                status === 'Good' ? "text-yellow-400 drop-shadow-[0_0_10px_rgba(250,204,21,0.5)]" :
                                    "text-red-400 drop-shadow-[0_0_10px_rgba(248,113,113,0.5)]"
                        )}>{status}</span>
                        <div className="mt-2 text-slate-400 text-sm bg-slate-800/50 px-4 py-1.5 rounded-full border border-white/10">
                            Avg Score: <span className="font-semibold text-white">{overallScore.toFixed(1)}/10</span>
                        </div>
                    </div>
                </div>

                <div className="glass-card rounded-3xl p-8 flex flex-col items-center justify-center text-center space-y-4 hover:bg-white/10 transition-colors">
                    <div className="p-3 bg-blue-500/10 rounded-full text-blue-400 mb-2">
                        <Target className="w-8 h-8" />
                    </div>
                    <span className="text-slate-400 font-bold uppercase text-xs tracking-widest">Technical Accuracy</span>
                    <span className="text-4xl font-bold text-white">{avgCorrectness}</span>
                    <span className="text-slate-500 text-sm">out of 10</span>
                </div>

                <div className="glass-card rounded-3xl p-8 flex flex-col items-center justify-center text-center space-y-4 hover:bg-white/10 transition-colors">
                    <div className="p-3 bg-purple-500/10 rounded-full text-purple-400 mb-2">
                        <TrendingUp className="w-8 h-8" />
                    </div>
                    <span className="text-slate-400 font-bold uppercase text-xs tracking-widest">Specificity</span>
                    <span className="text-4xl font-bold text-white">{avgSpecificity}</span>
                    <span className="text-slate-500 text-sm">out of 10</span>
                </div>
            </motion.div>

            <div className="space-y-6">
                <div className="flex items-center gap-4 mb-6">
                    <div className="p-2 bg-slate-800 rounded-lg border border-white/10">
                        <BrainCircuit className="w-6 h-6 text-cyan-400" />
                    </div>
                    <h2 className="text-2xl font-semibold text-white">Question Breakdown</h2>
                </div>

                {results.map((res, idx) => (
                    <motion.div variants={itemVariants} key={idx} className="glass-card rounded-2xl overflow-hidden border border-white/5 hover:border-cyan-500/30 transition-all duration-300">
                        <div className="bg-slate-900/40 p-4 border-b border-white/5 flex gap-4 items-center">
                            <span className="bg-slate-800 text-slate-300 text-xs font-bold px-2 py-1 rounded border border-white/5">Q{idx + 1}</span>
                            <h3 className="text-lg text-slate-200 font-medium leading-snug">{res.question}</h3>
                        </div>
                        <div className="p-6 grid md:grid-cols-2 gap-8">
                            <div className="space-y-2">
                                <label className="text-xs font-bold text-slate-500 uppercase tracking-wide block">Your Answer</label>
                                <div className="text-sm text-slate-300 leading-relaxed bg-black/20 p-4 rounded-xl border border-white/5 min-h-[100px]">
                                    "{res.answer}"
                                </div>
                            </div>
                            <div className="space-y-4">
                                <div className="bg-cyan-900/10 rounded-xl p-5 border border-cyan-500/10 relative overflow-hidden">
                                    <div className="absolute top-0 right-0 p-2 opacity-10">
                                        <Sparkles className="w-24 h-24 text-cyan-400" />
                                    </div>
                                    <div className="flex justify-between font-medium items-center mb-3 relative z-10">
                                        <span className="text-cyan-400 flex items-center gap-2 text-sm font-semibold">
                                            <Sparkles className="h-4 w-4" />
                                            AI Feedback
                                        </span>
                                        <span className={cn(
                                            "px-3 py-1 rounded-full text-xs border font-bold uppercase tracking-wide",
                                            res.parsed.overall === 'Strong' ? "bg-green-500/10 text-green-400 border-green-500/20" :
                                                res.parsed.overall === 'Weak' ? "bg-red-500/10 text-red-400 border-red-500/20" :
                                                    "bg-yellow-500/10 text-yellow-400 border-yellow-500/20"
                                        )}>{res.parsed.overall}</span>
                                    </div>
                                    <p className="text-slate-300 text-sm leading-relaxed italic relative z-10">
                                        "{res.parsed.feedback}"
                                    </p>
                                </div>

                                {res.parsed.suggestion && (
                                    <div className="flex items-start gap-3 p-4 rounded-xl bg-yellow-500/5 border border-yellow-500/10">
                                        <AlertTriangle className="h-5 w-5 text-yellow-500 shrink-0 mt-0.5" />
                                        <div>
                                            <span className="text-xs font-bold text-yellow-500 uppercase block mb-1">Improvement Suggestion</span>
                                            <p className="text-sm text-slate-400 leading-relaxed">{res.parsed.suggestion}</p>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    </motion.div>
                ))}
            </div>

            <motion.div variants={itemVariants} className="flex justify-center pt-8 pb-12">
                <Button
                    size="lg"
                    onClick={onReset}
                    className="neon-button rounded-full px-10 h-14 text-lg font-bold shadow-[0_0_20px_rgba(37,99,235,0.3)] hover:shadow-[0_0_40px_rgba(37,99,235,0.5)] transition-all hover:scale-105 active:scale-95"
                >
                    <RefreshCw className="mr-2 h-5 w-5" />
                    Start New Interview
                </Button>
            </motion.div>
        </motion.div>
    );
};

export default ResultsPage;

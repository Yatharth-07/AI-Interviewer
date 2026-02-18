import React from 'react';
import { Menu, Search, BrainCircuit } from 'lucide-react';
import { Button } from '../ui/button';

const Navbar = ({ user }) => {
    return (
        <nav className="sticky top-0 z-50 glass-card border-b border-white/5 bg-slate-950/50 backdrop-blur-xl">
            <div className="max-w-screen-xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between items-center h-16">

                    {/* Left: Logo */}
                    <div className="flex items-center gap-2 cursor-pointer group">
                        <div className="md:hidden mr-2">
                            <Menu className="h-6 w-6 text-slate-400" />
                        </div>
                        <div className="bg-slate-800 p-1.5 rounded-lg border border-white/10 group-hover:border-cyan-500/50 transition-colors">
                            <BrainCircuit className="w-6 h-6 text-cyan-400 group-hover:animate-pulse" />
                        </div>
                        <span className="text-xl md:text-2xl font-light tracking-tight text-white">
                            <span className="font-bold text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500">AI</span> Interviewer
                        </span>
                    </div>

                    {/* Middle: Search (optional, hidden on mobile) */}
                    <div className="hidden md:flex flex-1 max-w-xl mx-8">
                        <div className="relative w-full group">
                            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                                <Search className="h-4 w-4 text-slate-500 group-focus-within:text-cyan-400 transition-colors" />
                            </div>
                            <input
                                type="text"
                                className="glass-input block w-full pl-10 pr-3 py-2 rounded-full text-sm"
                                placeholder="Search interviews, templates..."
                            />
                        </div>
                    </div>

                    {/* Right: Actions */}
                    <div className="flex items-center gap-2 md:gap-4">
                        <div className="h-8 w-8 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-600 text-white flex items-center justify-center font-bold text-sm cursor-pointer hover:shadow-lg hover:shadow-cyan-500/20 transition-all border border-white/10">
                            {user?.name ? user.name.charAt(0).toUpperCase() : 'A'}
                        </div>
                    </div>

                </div>
            </div>
        </nav>
    );
};

export default Navbar;

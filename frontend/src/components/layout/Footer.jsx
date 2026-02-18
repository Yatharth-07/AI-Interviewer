import React from 'react';

const Footer = () => {
    return (
        <footer className="mt-auto border-t border-white/5 bg-slate-950/30 backdrop-blur-sm text-slate-500 py-6">
            <div className="max-w-screen-xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex flex-col md:flex-row justify-between items-center gap-4 text-sm">

                    <div className="flex items-center gap-6">
                        <span className="hover:text-cyan-400 cursor-pointer transition-colors">About</span>
                        <span className="hover:text-cyan-400 cursor-pointer transition-colors">Features</span>
                        <span className="hover:text-cyan-400 cursor-pointer transition-colors">Enterprise</span>
                    </div>

                    <div className="flex items-center gap-6">
                        <span className="hover:text-white cursor-pointer transition-colors">Privacy</span>
                        <span className="hover:text-white cursor-pointer transition-colors">Terms</span>
                        <span className="hover:text-white cursor-pointer transition-colors">Settings</span>
                    </div>

                </div>
            </div>
        </footer>
    );
};

export default Footer;

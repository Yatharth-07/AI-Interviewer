import React, { useRef, useState } from 'react';
import { Upload, FileText, CheckCircle, AlertCircle, Loader2, Cpu, Mic, Zap } from 'lucide-react';
import { Button } from '../components/ui/button';
import { cn } from '../lib/utils';
import axios from 'axios';
import { motion } from 'framer-motion';

const LandingPage = ({ onUploadSuccess, userName }) => {
    const [isDragging, setIsDragging] = useState(false);
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState(null);
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = () => {
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            validateAndSetFile(e.dataTransfer.files[0]);
        }
    };

    const handleFileSelect = (e) => {
        if (e.target.files && e.target.files[0]) {
            validateAndSetFile(e.target.files[0]);
        }
    };

    const validateAndSetFile = (selectedFile) => {
        const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
        if (!validTypes.includes(selectedFile.type) && !selectedFile.name.endsWith('.pdf') && !selectedFile.name.endsWith('.docx') && !selectedFile.name.endsWith('.txt')) {
            setError("Please upload a PDF, DOCX, or TXT file.");
            return;
        }
        setFile(selectedFile);
        setError(null);
    };

    const handleUpload = async () => {
        if (!file) return;

        setUploading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post('http://localhost:8000/api/upload_resume', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });

            const resumeText = response.data.resume_text;
            const interviewId = response.data.interview_id; // Capture ID

            const genResponse = await axios.post('http://localhost:8000/api/generate_questions', {
                resume_text: resumeText,
                interview_id: interviewId, // Pass ID
                num_questions: 5
            });

            onUploadSuccess({
                resumeText: resumeText,
                interviewId: interviewId, // Pass ID up
                questions: genResponse.data.questions_list || [],
                linkQuestions: genResponse.data.link_questions || [],
            });

        } catch (err) {
            console.error(err);
            setError("Failed to upload resume or generate questions. Please try again.");
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="flex flex-col items-center justify-center min-h-[85vh] px-4 animate-fade-in relative z-10">

            {/* Logo Area */}
            <div className="mb-14 text-center">
                <motion.div
                    initial={{ scale: 0.8, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    transition={{ duration: 0.5 }}
                    className="inline-flex items-center justify-center p-1 rounded-2xl bg-gradient-to-tr from-cyan-500 to-blue-500 mb-6"
                >
                    <div className="bg-slate-950 p-4 rounded-xl border border-white/10">
                        <Cpu className="w-8 h-8 text-cyan-400 animate-pulse-slow" />
                    </div>
                </motion.div>

                <h1 className="text-5xl md:text-7xl font-bold tracking-tight text-white mb-6">
                    <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-blue-500 to-purple-500">AI</span> Interviewer
                </h1>
                <p className="text-xl text-slate-400 max-w-lg mx-auto leading-relaxed">
                    Hello <span className="text-cyan-400 font-semibold">{userName || 'Candidate'}</span>. <br />Upload your resume to generate a personalized interview session.
                </p>
            </div>

            {/* Search/Upload Bar */}
            <motion.div
                initial={{ y: 20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.2, duration: 0.6 }}
                className="w-full max-w-2xl"
            >
                <div
                    className={cn(
                        "flex items-center justify-between w-full h-24 pl-8 pr-3 rounded-2xl border-2 transition-all duration-300 relative overflow-hidden group glass-card",
                        isDragging ? "border-cyan-500 bg-cyan-500/10 scale-[1.02]" : "border-white/10 hover:border-white/20",
                        file ? "border-green-500/50 bg-green-500/5" : ""
                    )}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                >
                    <div className="flex items-center gap-6 flex-1 cursor-pointer z-10" onClick={() => fileInputRef.current?.click()}>
                        <div className={cn("p-4 rounded-full transition-colors", file ? "bg-green-500/20 text-green-400" : "bg-white/5 text-slate-400 group-hover:text-cyan-400 group-hover:bg-cyan-400/10")}>
                            <SearchIcon file={file} />
                        </div>

                        <div className="flex flex-col items-start space-y-1">
                            <span className={cn("text-lg font-medium transition-colors", file ? "text-green-400" : "text-slate-200 group-hover:text-white")}>
                                {file ? file.name : "Drop resume or click to browse"}
                            </span>
                            {!file && <span className="text-sm text-slate-500">Supports PDF, DOCX, TXT</span>}
                        </div>

                        <input
                            type="file"
                            ref={fileInputRef}
                            className="hidden"
                            onChange={handleFileSelect}
                            accept=".pdf,.docx,.txt"
                        />
                    </div>

                    {file && (
                        <Button
                            className="rounded-xl neon-button px-8 h-12 z-10 text-base font-semibold"
                            onClick={handleUpload}
                            disabled={uploading}
                        >
                            {uploading ? <Loader2 className="h-5 w-5 animate-spin" /> : "Begin Interview"}
                        </Button>
                    )}
                </div>

                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="mt-4 flex items-center justify-center p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm"
                    >
                        <AlertCircle className="h-4 w-4 mr-2" />
                        {error}
                    </motion.div>
                )}
            </motion.div>

            {/* Features Chips */}
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.5, duration: 0.8 }}
                className="mt-16 flex flex-wrap gap-4 justify-center"
            >
                <FeatureChip icon={<FileText className="w-4 h-4" />} label="Resume Parsing" />
                <FeatureChip icon={<Mic className="w-4 h-4" />} label="Voice Interaction" />
                <FeatureChip icon={<Zap className="w-4 h-4" />} label="Real-time Feedback" />
            </motion.div>

        </div>
    );
};

const SearchIcon = ({ file }) => {
    if (file) return <CheckCircle className="h-6 w-6" />;
    return <Upload className="h-6 w-6" />;
}

const FeatureChip = ({ icon, label }) => (
    <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-white/5 border border-white/5 text-slate-400 text-sm hover:bg-white/10 hover:border-white/10 transition-colors cursor-default">
        {icon}
        <span>{label}</span>
    </div>
);

export default LandingPage;

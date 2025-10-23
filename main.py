import React, { useState, useCallback } from 'react';
import SmartInput from './components/SmartInput';
import GapAnalysisReport from './components/GapAnalysisReport';
import Loader from './components/Loader';
import { TargetIcon } from './components/icons/TargetIcon';
import { ProfileIcon } from './components/icons/ProfileIcon';
import { SparklesIcon } from './components/icons/SparklesIcon';
import { JobAnalysisResult, EmployeeProfileResult, GapAnalysisResult, FileInput } from './types';
import { analyzeJobDescription, analyzeEmployeeProfile, performGapAnalysis } from './services/geminiService';

interface SmartInputValue {
    text: string;
    file: FileInput | null;
}

const App: React.FC = () => {
    const [jobInput, setJobInput] = useState<SmartInputValue>({ text: '', file: null });
    const [employeeInput, setEmployeeInput] = useState<SmartInputValue>({ text: '', file: null });
    
    const [jobResult, setJobResult] = useState<JobAnalysisResult | null>(null);
    const [employeeResult, setEmployeeResult] = useState<EmployeeProfileResult | null>(null);
    const [gapResult, setGapResult] = useState<GapAnalysisResult | null>(null);
    
    const [isLoading, setIsLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);

    const handleGenerateAnalysis = useCallback(async () => {
        if ((!jobInput.text.trim() && !jobInput.file) || (!employeeInput.text.trim() && !employeeInput.file)) {
            setError('Both a target role and an employee profile must be provided.');
            return;
        }

        setIsLoading(true);
        setError(null);
        setGapResult(null);
        setJobResult(null);
        setEmployeeResult(null);

        try {
            // Step 1: Analyze Job Description
            const jobAnalysis = await analyzeJobDescription({ text: jobInput.text, file: jobInput.file });
            setJobResult(jobAnalysis);

            // Step 2: Analyze Employee Profile
            const employeeAnalysis = await analyzeEmployeeProfile({ text: employeeInput.text, file: employeeInput.file });
            setEmployeeResult(employeeAnalysis);

            // Step 3: Perform Gap Analysis
            const gapAnalysis = await performGapAnalysis(jobAnalysis, employeeAnalysis);
            setGapResult(gapAnalysis);

        } catch (e) {
            console.error(e);
            const errorMessage = e instanceof Error ? e.message : 'An unknown error occurred during analysis.';
            setError(`Analysis Failed: ${errorMessage}`);
        } finally {
            setIsLoading(false);
        }
    }, [jobInput, employeeInput]);

    const isButtonDisabled = isLoading || (!jobInput.text.trim() && !jobInput.file) || (!employeeInput.text.trim() && !employeeInput.file);

    return (
        <div className="min-h-screen bg-slate-50 font-sans">
            <header className="bg-white shadow-sm sticky top-0 z-10">
                <div className="max-w-screen-xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
                    <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                        AI Talent Development Planner
                    </h1>
                    <p className="text-slate-500 mt-1">
                        Align talent with opportunity through intelligent skill gap analysis.
                    </p>
                </div>
            </header>
            
            <main className="max-w-screen-xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <div className="bg-white p-4 sm:p-8 rounded-xl shadow-lg border border-slate-200">
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                        <SmartInput
                            id="job-description"
                            label="Target Role"
                            icon={<TargetIcon />}
                            placeholder="Paste a job description or upload a document..."
                            value={jobInput}
                            onValueChange={setJobInput}
                            disabled={isLoading}
                        />
                        <SmartInput
                            id="employee-profile"
                            label="Employee Profile"
                            icon={<ProfileIcon />}
                            placeholder="Paste a resume or upload a profile..."
                            value={employeeInput}
                            onValueValueChange={setEmployeeInput}
                            disabled={isLoading}
                        />
                    </div>

                    <div className="mt-8 text-center">
                        <button
                            onClick={handleGenerateAnalysis}
                            disabled={isButtonDisabled}
                            className="inline-flex items-center justify-center px-8 py-4 border border-transparent text-base font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:bg-slate-300 disabled:cursor-not-allowed transition-all transform hover:scale-105"
                        >
                            {isLoading ? (
                                <Loader />
                            ) : (
                                <>
                                    <SparklesIcon />
                                    <span className="ml-3">Generate Development Plan</span>
                                </>
                            )}
                        </button>
                         {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
                    </div>
                </div>

                <div className="mt-8">
                    <GapAnalysisReport 
                        gapResult={gapResult}
                        jobResult={jobResult}
                        employeeResult={employeeResult}
                        isLoading={isLoading}
                    />
                </div>

                 <footer className="text-center mt-12 mb-4 text-sm text-slate-500">
                    <p>Powered by the Google Gemini API</p>
                </footer>
            </main>
        </div>
    );
};

export default App;

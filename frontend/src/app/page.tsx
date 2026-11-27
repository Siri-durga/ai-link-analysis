'use client';

import React, { useState } from 'react';
import { Navbar } from '@/components/Navbar';
import { HeroSection } from '@/components/HeroSection';
import { FeaturesSection } from '@/components/FeaturesSection';
import { HowItWorksSection } from '@/components/HowItWorksSection';
import { LoadingState } from '@/components/LoadingState';
import { ErrorState } from '@/components/ErrorState';
import { ResultsDashboard } from '@/components/dashboard/ResultsDashboard';
import { Footer } from '@/components/Footer';
import { analyzeWebsite } from '@/lib/api';
import { LinkAnalysisResponse } from '@/types/analysis';

export default function Home() {
  const [currentUrl, setCurrentUrl] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<Error | null>(null);
  const [analysisData, setAnalysisData] = useState<LinkAnalysisResponse | null>(null);

  const handleAnalyze = async (targetUrl: string) => {
    setCurrentUrl(targetUrl);
    setIsLoading(true);
    setError(null);
    setAnalysisData(null);

    // Smooth scroll to analysis area
    window.scrollTo({ top: 0, behavior: 'smooth' });

    try {
      const data = await analyzeWebsite(targetUrl);
      setAnalysisData(data);
    } catch (err: unknown) {
      console.error('Analysis failed:', err);
      setError(err instanceof Error ? err : new Error('Failed to analyze website.'));
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setIsLoading(false);
    setError(null);
    setAnalysisData(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleRetry = () => {
    if (currentUrl) {
      handleAnalyze(currentUrl);
    }
  };

  return (
    <div className="min-h-screen flex flex-col justify-between bg-[#070B12] text-slate-100">
      <Navbar onReset={handleReset} />

      <main className="flex-1">
        {isLoading ? (
          <LoadingState url={currentUrl} />
        ) : error ? (
          <ErrorState error={error} onRetry={handleRetry} onReset={handleReset} />
        ) : analysisData ? (
          <ResultsDashboard data={analysisData} onReset={handleReset} />
        ) : (
          <>
            <HeroSection
              onAnalyze={handleAnalyze}
              isLoading={isLoading}
              initialUrl={currentUrl}
            />
            <FeaturesSection />
            <HowItWorksSection />
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}

'use client';

import React, { useState } from 'react';
import { LinkAnalysisResponse } from '@/types/analysis';
import { OverviewSection } from './OverviewSection';
import { CompetitorSection } from './CompetitorSection';
import { SearchQueriesSection } from './SearchQueriesSection';
import { SeoSection } from './SeoSection';
import { ServicesSection } from './ServicesSection';
import { AudienceSection } from './AudienceSection';
import { MetadataSection } from './MetadataSection';
import { DisclaimerSection } from './DisclaimerSection';
import { downloadJsonReport, exportPdfReport } from '@/lib/export';
import { 
  ArrowLeft, 
  Download, 
  FileJson, 
  FileText, 
  RotateCcw, 
  Building2, 
  Swords, 
  Search, 
  LineChart, 
  Briefcase, 
  Users, 
  Cpu 
} from 'lucide-react';

interface ResultsDashboardProps {
  data: LinkAnalysisResponse;
  onReset: () => void;
}

const NAV_ITEMS = [
  { id: 'section-overview', label: 'Overview', icon: Building2 },
  { id: 'section-competitors', label: 'Competitors', icon: Swords },
  { id: 'section-queries', label: 'Search Queries', icon: Search },
  { id: 'section-seo', label: 'SEO Improvements', icon: LineChart },
  { id: 'section-services', label: 'Top Services', icon: Briefcase },
  { id: 'section-audience', label: 'Target Audience', icon: Users },
  { id: 'section-meta', label: 'System Meta', icon: Cpu },
];

export const ResultsDashboard: React.FC<ResultsDashboardProps> = ({ data, onReset }) => {
  const [isExportingPdf, setIsExportingPdf] = useState(false);
  const [activeTab, setActiveTab] = useState('section-overview');

  const handleExportPdf = async () => {
    setIsExportingPdf(true);
    try {
      await exportPdfReport('analysis-report-container', data.brand.name);
    } finally {
      setIsExportingPdf(false);
    }
  };

  const handleDownloadJson = () => {
    downloadJsonReport(data);
  };

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Top Action Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <button
          onClick={onReset}
          className="inline-flex items-center gap-2 text-sm font-semibold text-slate-300 hover:text-white transition-colors cursor-pointer self-start sm:self-auto group"
        >
          <ArrowLeft className="h-4 w-4 text-slate-400 group-hover:-translate-x-1 transition-transform" />
          <span>Analyze Another Website</span>
        </button>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-2.5">
          {/* Download JSON */}
          <button
            onClick={handleDownloadJson}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700/80 bg-slate-800/80 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:border-slate-600 hover:bg-slate-700 hover:text-white transition-all cursor-pointer shadow-sm"
          >
            <FileJson className="h-4 w-4 text-indigo-400" />
            <span>Export JSON</span>
          </button>

          {/* Download PDF */}
          <button
            onClick={handleExportPdf}
            disabled={isExportingPdf}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700/80 bg-slate-800/80 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:border-slate-600 hover:bg-slate-700 hover:text-white transition-all cursor-pointer shadow-sm disabled:opacity-50"
          >
            {isExportingPdf ? (
              <div className="h-4 w-4 animate-spin rounded-full border-2 border-indigo-400 border-t-transparent" />
            ) : (
              <FileText className="h-4 w-4 text-blue-400" />
            )}
            <span>{isExportingPdf ? 'Exporting PDF...' : 'Download PDF'}</span>
          </button>

          {/* Reset button */}
          <button
            onClick={onReset}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-900/60 px-3 py-2 text-xs font-medium text-slate-400 hover:border-slate-700 hover:bg-slate-800 hover:text-white transition-all cursor-pointer"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Clear</span>
          </button>
        </div>
      </div>

      {/* Sticky Tab Navigation Bar */}
      <div className="sticky top-16 z-40 -mx-4 px-4 sm:-mx-6 sm:px-6 lg:-mx-8 lg:px-8 py-2.5 bg-[#070B12]/90 backdrop-blur-xl border-b border-slate-800/80 overflow-x-auto">
        <div className="flex items-center gap-1 min-w-max">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <a
                key={item.id}
                href={`#${item.id}`}
                onClick={() => setActiveTab(item.id)}
                className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold transition-all ${
                  isActive
                    ? 'bg-indigo-600/15 text-indigo-300 border border-indigo-500/30 shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`}
              >
                <Icon className={`h-3.5 w-3.5 ${isActive ? 'text-indigo-400' : 'text-slate-500'}`} />
                <span>{item.label}</span>
              </a>
            );
          })}
        </div>
      </div>

      {/* Printable / Viewable Report Container */}
      <div id="analysis-report-container" className="space-y-12 pb-16">
        {/* 1. Overview */}
        <OverviewSection
          brand={data.brand}
          website={data.website}
          analysis={data.analysis}
          meta={data.meta}
        />

        {/* 2. Competitors */}
        <CompetitorSection
          data={data.analysis.competitor_analysis}
          brandName={data.brand.name}
        />

        {/* 3. Target Search Queries */}
        <SearchQueriesSection
          queries={data.analysis.target_search_queries}
        />

        {/* 4. SEO Improvements */}
        <SeoSection
          data={data.analysis.seo_improvements}
        />

        {/* 5. Top Services */}
        <ServicesSection
          services={data.analysis.top_services}
        />

        {/* 6. Target Audience */}
        <AudienceSection
          data={data.analysis.target_audience}
        />

        {/* 7. System Meta */}
        <MetadataSection
          meta={data.meta}
        />

        {/* 8. Disclaimer */}
        <DisclaimerSection
          disclaimerText={data.meta.disclaimer}
        />
      </div>
    </div>
  );
};

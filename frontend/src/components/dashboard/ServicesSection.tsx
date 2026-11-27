'use client';

import React from 'react';
import { TopServiceItem } from '@/types/analysis';
import { Briefcase, CheckCircle2, Sparkles, Building, UserCheck } from 'lucide-react';

interface ServicesSectionProps {
  services: TopServiceItem[];
}

export const ServicesSection: React.FC<ServicesSectionProps> = ({ services }) => {
  return (
    <section id="section-services" className="scroll-mt-24 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-violet-500/10 text-violet-400">
              <Briefcase className="h-5 w-5" />
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Top Services & Offerings</h3>
          </div>
          <p className="mt-1 text-sm text-slate-400">
            Identified primary offerings categorized by source extraction and commercial value proposition.
          </p>
        </div>
      </div>

      {/* Services Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {services.map((svc, idx) => {
          const isFromWebsite = svc.source === 'from_website';

          return (
            <div
              key={idx}
              className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/50 p-5 hover:border-violet-500/30 transition-all duration-200 shadow-lg"
            >
              <div>
                {/* Header with Source Badge */}
                <div className="flex items-start justify-between gap-2 mb-3">
                  <h4 className="text-base font-bold text-white tracking-tight">{svc.name}</h4>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[10px] font-semibold border ${
                      isFromWebsite
                        ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/20'
                        : 'bg-violet-500/10 text-violet-300 border-violet-500/20'
                    }`}
                  >
                    {isFromWebsite ? 'From Website' : 'Inferred'}
                  </span>
                </div>

                {/* Description */}
                <p className="text-xs text-slate-300 leading-relaxed mb-4">{svc.description}</p>
              </div>

              {/* Target & Benefit Footers */}
              <div className="space-y-2 pt-3 border-t border-slate-800/80 text-xs">
                <div className="flex items-center gap-2 text-slate-300">
                  <Building className="h-3.5 w-3.5 text-slate-400 flex-shrink-0" />
                  <span>{svc.target_industry}</span>
                </div>

                <div className="flex items-center gap-2 text-slate-300">
                  <UserCheck className="h-3.5 w-3.5 text-slate-400 flex-shrink-0" />
                  <span>{svc.target_customer}</span>
                </div>

                <div className="mt-2 rounded-lg bg-violet-950/20 border border-violet-500/20 p-2 text-violet-200">
                  <span className="font-semibold block text-[11px] text-violet-300">Main Benefit / ROI:</span>
                  <span className="text-xs">{svc.main_benefit}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};

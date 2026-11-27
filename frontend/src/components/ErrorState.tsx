'use client';

import React from 'react';
import { AlertTriangle, RefreshCw, ArrowLeft, ShieldAlert } from 'lucide-react';

interface ErrorStateProps {
  error: Error | null;
  onRetry: () => void;
  onReset: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ error, onRetry, onReset }) => {
  const errMessage = error?.message || 'An unexpected error occurred while analyzing the website.';
  const errCode = (error as unknown as { code?: string })?.code || 'ANALYSIS_ERROR';

  const isSsrf = errCode === 'SSRF_BLOCKED' || errMessage.toLowerCase().includes('ssrf');
  const isValidation = errCode === 'VALIDATION_ERROR' || errMessage.toLowerCase().includes('url must start');
  const isBotBlocked = errCode === 'BOT_BLOCKED_OR_FORBIDDEN' || errMessage.includes('403');
  const isTimeout = errCode === 'GATEWAY_TIMEOUT' || errCode === 'FETCH_TIMEOUT';

  return (
    <div className="mx-auto max-w-xl px-4 py-16 text-center">
      <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-400 shadow-xl shadow-rose-500/10 mb-6">
        {isSsrf ? <ShieldAlert className="h-8 w-8" /> : <AlertTriangle className="h-8 w-8" />}
      </div>

      <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-semibold bg-rose-500/10 text-rose-300 border border-rose-500/20 mb-3">
        Error Code: {errCode}
      </div>

      <h2 className="text-2xl font-bold tracking-tight text-white">Analysis Request Failed</h2>
      
      <p className="mt-3 text-sm text-slate-300 leading-relaxed max-w-md mx-auto">
        {errMessage}
      </p>

      {/* Helpful Context Tips based on error type */}
      <div className="mt-6 text-left max-w-md mx-auto p-4 rounded-xl border border-slate-800 bg-slate-900/60 text-xs text-slate-400 space-y-1.5">
        <p className="font-semibold text-slate-300">Suggestions:</p>
        {isSsrf && (
          <p>• The target URL resolved to a private, loopback, or cloud metadata address blocked for security.</p>
        )}
        {isValidation && (
          <p>• Make sure the URL includes `https://` or `http://` and has a valid domain name.</p>
        )}
        {isBotBlocked && (
          <p>• The target site returned HTTP 403 or is protected behind an anti-bot challenge (e.g. Cloudflare / Akamai).</p>
        )}
        {isTimeout && (
          <p>• The target server took too long to respond or the Render cloud container was initializing. Please try again.</p>
        )}
        <p>• Try testing another public website such as `https://www.flipkart.com` or `https://stripe.com`.</p>
      </div>

      {/* Action Buttons */}
      <div className="mt-8 flex items-center justify-center gap-3">
        <button
          onClick={onReset}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-800 px-5 py-2.5 text-xs font-semibold text-slate-200 hover:bg-slate-700 hover:text-white transition-all cursor-pointer"
        >
          <ArrowLeft className="h-4 w-4" />
          <span>Enter Different URL</span>
        </button>

        <button
          onClick={onRetry}
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-indigo-600/30 hover:bg-indigo-500 active:scale-95 transition-all cursor-pointer"
        >
          <RefreshCw className="h-4 w-4" />
          <span>Retry Analysis</span>
        </button>
      </div>
    </div>
  );
};

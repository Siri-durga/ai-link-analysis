# LinkLens AI — Modern Website Intelligence Frontend

[![Next.js](https://img.shields.io/badge/Next.js-16.4-black.svg?logo=next.js)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue.svg?logo=typescript)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-4.0-38B2AC.svg?logo=tailwind-css)](https://tailwindcss.com/)
[![Deployed on Vercel](https://img.shields.io/badge/Vercel-Deployment%20Ready-black.svg?logo=vercel)](https://vercel.com/)

A modern, responsive, enterprise-grade AI analytics dashboard built with **Next.js (App Router)**, **TypeScript**, **Tailwind CSS**, and **Lucide React**. It seamlessly connects to the deployed FastAPI backend at `https://ai-link-analysis-4jqt.onrender.com` to deliver real-time competitive intelligence, SEO architecture, search queries, top services, and audience segmentation reports.

---

## Features & Capabilities

- **Executive Intelligence Dashboard**:
  - **Overview**: Brand categorization, executive summary, live cache status indicators, and key metric badges.
  - **Competitor Analysis**: Direct & category competitors with standout capabilities, weaknesses, market opportunities, and a structured attribute comparison matrix.
  - **Target Search Queries**: Exactly 5 intent-mapped queries (Commercial, Informational, Navigational) with platform attribution (Google, LinkedIn, X, etc.) and individual/bulk copy-to-clipboard actions.
  - **SEO Improvements**: Primary, secondary, long-tail, and commercial keyword clusters, recommended title tag with structure rationale, optimized meta description with character count indicators, and supporting landing page recommendations.
  - **Top Services**: 5 key offerings with `from_website` vs `inferred` source attribution, target customers, and ROI benefit statements.
  - **Target Audience**: Primary & secondary buyer personas, vertical industries, business models (B2B, B2C, Enterprise), customer pain points, and a structured persona requirement table.
  - **System Telemetry**: AI model name, total latency, LLM latency, input/output token usage, and cache status.
  - **Integrity Disclaimer**: Prominently highlights that competitors are AI-generated suggestions without fabricated volume metrics.
- **Interactive Capabilities**:
  - One-click copy for individual search queries or all 5 queries.
  - Export comprehensive report as structured JSON.
  - Export multi-page executive PDF report using client-side canvas rendering.
  - Smooth sticky-tab jump navigation between all report sections.
  - Real-time client & server validation with friendly error states.
  - Multi-step loading experience with Render cold-start handling.

---

## Tech Stack

- **Framework**: Next.js 16 (App Router with Turbopack)
- **Language**: TypeScript
- **Styling**: Tailwind CSS v4 (Glassmorphic dark navy/charcoal enterprise aesthetic)
- **Icons**: Lucide React
- **PDF Export**: jsPDF & html2canvas

---

## Local Development Setup

### 1. Prerequisites
- Node.js 18.18+ or 20+ (tested on Node v24.12.0)
- npm or pnpm

### 2. Installation
Navigate to the `frontend` directory and install dependencies:
```bash
cd frontend
npm install
```

### 3. Environment Configuration
Create a `.env.local` file (or copy `.env.example`):
```bash
cp .env.example .env.local
```

Ensure `NEXT_PUBLIC_API_BASE_URL` points to your deployed backend:
```env
NEXT_PUBLIC_API_BASE_URL=https://ai-link-analysis-4jqt.onrender.com
```

### 4. Run Development Server
```bash
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

### 5. Production Build & Test
```bash
npm run build
npm run start
```

---

## Vercel Deployment Guide

Deploying LinkLens AI to Vercel takes less than 2 minutes:

### Option 1: Vercel Dashboard (Recommended)
1. Push your repository to GitHub.
2. Go to [Vercel](https://vercel.com/) and click **Add New...** $\rightarrow$ **Project**.
3. Import your GitHub repository.
4. Set the **Root Directory** to `frontend`.
5. Under **Environment Variables**, add:
   - **Key**: `NEXT_PUBLIC_API_BASE_URL`
   - **Value**: `https://ai-link-analysis-4jqt.onrender.com`
6. Click **Deploy**. Vercel will automatically build and assign a global CDN URL (e.g. `https://linklens-ai.vercel.app`).

### Option 2: Vercel CLI
```bash
cd frontend
npm install -g vercel
vercel
# Follow prompts, set NEXT_PUBLIC_API_BASE_URL when asked
```

---

## Live Integration Verification

The frontend has been verified against the live Render backend (`https://ai-link-analysis-4jqt.onrender.com`):
- **Live Test URL**: `https://www.flipkart.com`
- **Backend Model**: `gemini-3.5-flash`
- **Status**: 200 OK
- **Sections Verified**:
  - Competitor Analysis (Amazon India, JioMart, Meesho)
  - Target Search Queries (5 queries across Google, LinkedIn, X, Instagram)
  - SEO Improvements (Primary keyword, clusters, title, meta description)
  - Top Services (5 services with from_website/inferred badges)
  - Target Audience (Personas, industries, pain points, requirement table)
- **Error Handling**: Tested SSRF blocks and malformed URLs (`not-a-valid-url`) returning clean HTTP 422/400 alerts.

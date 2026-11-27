import { NextRequest, NextResponse } from 'next/server';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'https://ai-link-analysis-4jqt.onrender.com';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const targetUrl = body.url;

    if (!targetUrl || typeof targetUrl !== 'string') {
      return NextResponse.json(
        {
          success: false,
          error: {
            code: 'VALIDATION_ERROR',
            message: 'A valid website URL is required.',
          },
        },
        { status: 400 }
      );
    }

    const endpoint = `${API_BASE_URL.replace(/\/$/, '')}/link-analysis`;

    // 90s timeout to gracefully accommodate Render cold starts
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 90000);

    const backendRes = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify({ url: targetUrl }),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    const data = await backendRes.json().catch(() => null);

    if (!backendRes.ok) {
      return NextResponse.json(
        data || {
          success: false,
          error: {
            code: `HTTP_${backendRes.status}`,
            message: `Backend returned status ${backendRes.status}`,
          },
        },
        { status: backendRes.status }
      );
    }

    return NextResponse.json(data);
  } catch (error: unknown) {
    const isAbort = error instanceof Error && error.name === 'AbortError';
    return NextResponse.json(
      {
        success: false,
        error: {
          code: isAbort ? 'GATEWAY_TIMEOUT' : 'CONNECTION_ERROR',
          message: isAbort
            ? 'The analysis request timed out. The backend server might be performing a cold-start. Please try again.'
            : 'Unable to connect to the backend analysis server. Please check your network connection.',
        },
      },
      { status: isAbort ? 504 : 502 }
    );
  }
}

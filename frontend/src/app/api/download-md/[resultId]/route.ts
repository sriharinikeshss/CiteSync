import { NextRequest, NextResponse } from 'next/server';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function GET(
    request: NextRequest,
    context: { params: Promise<{ resultId: string }> }
) {
    try {
        const { resultId } = await context.params;
        const backendUrl = `${API_BASE}/download-md/${resultId}`;

        const response = await fetch(backendUrl);

        if (!response.ok) {
            return NextResponse.json(
                { error: 'File not found on backend' },
                { status: response.status }
            );
        }

        const headers = new Headers();
        const contentType = response.headers.get('Content-Type');
        const contentDisposition = response.headers.get('Content-Disposition');
        const contentLength = response.headers.get('Content-Length');

        if (contentType) headers.set('Content-Type', contentType);
        if (contentDisposition) headers.set('Content-Disposition', contentDisposition);
        if (contentLength) headers.set('Content-Length', contentLength);

        return new NextResponse(response.body, {
            status: 200,
            headers,
        });
    } catch (error) {
        console.error('Proxy download error:', error);
        return NextResponse.json(
            { error: 'Internal Server Error' },
            { status: 500 }
        );
    }
}

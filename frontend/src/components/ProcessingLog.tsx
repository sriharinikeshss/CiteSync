'use client';

import { useEffect, useRef } from 'react';

interface Props {
    lines: string[];
    total: number;
}

export default function ProcessingLog({ lines, total }: Props) {
    const endRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        endRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [lines]);

    const progress = Math.round((lines.length / total) * 100);

    return (
        <div style={{
            borderRadius: 14,
            overflow: 'hidden',
            boxShadow: '0 24px 64px rgba(0,0,0,0.18)',
            width: '100%',
            maxWidth: 800,
        }}>
            {/* Terminal titlebar */}
            <div style={{
                background: '#1e293b',
                padding: '14px 20px',
                display: 'flex',
                alignItems: 'center',
                gap: 14,
            }}>
                <div style={{ display: 'flex', gap: 7 }}>
                    <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#EF4444' }} />
                    <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#F59E0B' }} />
                    <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#10B981' }} />
                </div>

                <div style={{ flex: 1, textAlign: 'center' }}>
                    <span style={{
                        fontSize: '0.75rem', fontWeight: 600,
                        letterSpacing: '0.06em', color: '#94a3b8',
                        textTransform: 'uppercase',
                    }}>CiteSync Pipeline</span>
                </div>

                <span style={{
                    color: 'rgba(255,255,255,0.5)', fontSize: '0.8rem',
                    fontWeight: 500, fontVariantNumeric: 'tabular-nums',
                }}>{progress}%</span>
            </div>

            {/* Progress bar */}
            <div style={{ height: 2, background: '#334155' }}>
                <div style={{
                    height: '100%',
                    background: 'var(--accent)',
                    width: `${progress}%`,
                    transition: 'width 0.5s ease',
                }} />
            </div>

            {/* Log body */}
            <div style={{
                fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
                fontSize: '0.95rem',
                lineHeight: 1.65,
                padding: '24px 28px',
                minHeight: 400,
                maxHeight: 520,
                overflowY: 'auto',
                background: '#0F172A',
            }}>
                {lines.map((line, i) => (
                    <div key={i} style={{
                        display: 'flex', alignItems: 'baseline', gap: 10,
                        marginBottom: 10,
                        animation: 'fadeInUp 0.3s ease both',
                    }}>
                        <span style={{ color: '#34d399', flexShrink: 0 }}>✓</span>
                        <span style={{ color: '#475569', userSelect: 'none' }}>[{String(i + 1).padStart(2, '0')}]</span>
                        <span style={{ color: '#cbd5e1' }}>{line}</span>
                    </div>
                ))}

                {lines.length < total && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 8 }}>
                        <span className="pulse-dot" style={{
                            display: 'inline-block', width: 8, height: 8,
                            borderRadius: '50%', background: '#F59E0B', marginLeft: 2,
                        }} />
                        <span style={{ color: '#64748b', fontSize: '0.9rem' }}>Processing…</span>
                    </div>
                )}
                <div ref={endRef} />
            </div>
        </div>
    );
}

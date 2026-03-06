'use client';

import { useEffect, useState } from 'react';
import { ComplianceReport } from '@/lib/api';

interface Props {
    compliance: ComplianceReport;
    style: string;
    ai_active: boolean;
}

function AnimatedScore({ score }: { score: number }) {
    const [val, setVal] = useState(0);
    const radius = 48;
    const circ = 2 * Math.PI * radius;
    const offset = circ - (val / 100) * circ;
    const color = score >= 80 ? '#059669' : score >= 55 ? '#D97706' : '#DC2626';

    useEffect(() => {
        const t = setTimeout(() => {
            let n = 0;
            const id = setInterval(() => {
                n = Math.min(n + 1, score);
                setVal(n);
                if (n >= score) clearInterval(id);
            }, 18);
            return () => clearInterval(id);
        }, 200);
        return () => clearTimeout(t);
    }, [score]);

    return (
        <div style={{ position: 'relative', width: 120, height: 120, flexShrink: 0 }}>
            <svg width="120" height="120" style={{ transform: 'rotate(-90deg)' }}>
                <circle cx="60" cy="60" r={radius} fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="8" />
                <circle cx="60" cy="60" r={radius} fill="none" stroke={color} strokeWidth="8"
                    strokeDasharray={circ} strokeDashoffset={offset} strokeLinecap="round"
                    style={{ transition: 'stroke-dashoffset 0.02s linear' }} />
            </svg>
            <div style={{
                position: 'absolute', inset: 0, display: 'flex',
                flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
            }}>
                <div style={{ fontSize: '2rem', fontWeight: 800, color, lineHeight: 1 }}>{val}</div>
                <div style={{ fontSize: '0.7rem', color: 'rgba(255,255,255,0.4)', fontWeight: 600, marginTop: 2 }}>/ 100</div>
            </div>
        </div>
    );
}

export default function ComplianceDashboard({ compliance, style, ai_active }: Props) {
    const { score, label, changes_applied, citation_issues, formatting_issues } = compliance;
    const errorCount = citation_issues.filter(i => i.severity === 'error').length;
    const warnCount = citation_issues.filter(i => i.severity === 'warning').length;
    const allIssues = formatting_issues.length + errorCount + warnCount;

    return (
        <div style={{
            background: 'linear-gradient(135deg, #0F2040 0%, #1E3A5F 100%)',
            borderRadius: 16, padding: '28px 32px',
            display: 'flex', alignItems: 'center', gap: 28,
            flexWrap: 'wrap', position: 'relative',
        }}>
            {/* AI badge */}
            <div style={{
                position: 'absolute', top: 16, right: 20,
                display: 'flex', alignItems: 'center', gap: 6,
                background: ai_active ? 'rgba(52,211,153,0.12)' : 'rgba(255,255,255,0.06)',
                border: `1px solid ${ai_active ? 'rgba(52,211,153,0.25)' : 'rgba(255,255,255,0.12)'}`,
                padding: '4px 12px', borderRadius: 20,
                fontSize: '0.72rem', fontWeight: 600,
                color: ai_active ? '#34D399' : 'rgba(255,255,255,0.5)',
                letterSpacing: '0.04em', textTransform: 'uppercase',
            }}>
                {ai_active ? '✨ AI Assisted' : '⚙️ Heuristic'}
            </div>

            <AnimatedScore score={score} />

            <div style={{ flex: 1, minWidth: 180 }}>
                <div style={{ color: 'rgba(255,255,255,0.45)', fontSize: '0.75rem', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: 4 }}>
                    Compliance · {style}
                </div>
                <div style={{ color: 'white', fontWeight: 700, fontSize: '1.25rem', marginBottom: 16, lineHeight: 1.3 }}>
                    {label}
                </div>
                <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap' }}>
                    {[
                        { label: 'Corrections', value: changes_applied.length, color: '#34D399' },
                        { label: 'Issues', value: allIssues, color: allIssues > 0 ? '#FBBF24' : '#34D399' },
                        { label: 'Errors', value: errorCount, color: errorCount > 0 ? '#F87171' : '#34D399' },
                    ].map((m) => (
                        <div key={m.label}>
                            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: m.color, lineHeight: 1 }}>{m.value}</div>
                            <div style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', marginTop: 2 }}>{m.label}</div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Applied corrections */}
            {changes_applied.length > 0 && (
                <div style={{
                    borderLeft: '1px solid rgba(255,255,255,0.08)',
                    paddingLeft: 24, maxWidth: 380, flexShrink: 0,
                }}>
                    <div style={{ fontSize: '0.72rem', color: 'rgba(255,255,255,0.35)', letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: 10 }}>
                        Applied Corrections
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                        {changes_applied.slice(0, 5).map((c, i) => (
                            <div key={i} style={{
                                display: 'flex', alignItems: 'baseline', gap: 8,
                                fontSize: '0.85rem', color: 'rgba(255,255,255,0.7)', lineHeight: 1.45,
                            }}>
                                <span style={{ color: '#34D399', flexShrink: 0 }}>✓</span>
                                <span>{c}</span>
                            </div>
                        ))}
                        {changes_applied.length > 5 && (
                            <div style={{ fontSize: '0.78rem', color: 'rgba(255,255,255,0.3)', marginTop: 2 }}>
                                +{changes_applied.length - 5} more
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}

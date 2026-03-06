'use client';

import { useState } from 'react';
import { ComplianceReport } from '@/lib/api';

type Tab = 'issues' | 'changes';

export default function IssueLedger({ compliance }: { compliance: ComplianceReport }) {
    const [tab, setTab] = useState<Tab>('issues');
    const { citation_issues, formatting_issues, changes_applied } = compliance;

    const allIssues = [
        ...citation_issues,
        ...formatting_issues.map(msg => ({ severity: 'warning', code: 'FORMAT', message: msg, location: undefined })),
    ];

    const tabBtn = (t: Tab, label: string, count: number, countColor: string) => (
        <button onClick={() => setTab(t)} style={{
            flex: 1, padding: '12px 8px', textAlign: 'center', cursor: 'pointer',
            fontFamily: 'inherit', background: 'transparent', border: 'none',
            borderBottom: tab === t ? '2px solid var(--primary)' : '2px solid transparent',
            color: tab === t ? 'var(--text-primary)' : 'var(--text-muted)',
            fontWeight: tab === t ? 600 : 400,
            fontSize: '0.88rem',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6,
            transition: 'all 0.15s',
        }}>
            {label}
            {count > 0 && (
                <span style={{
                    background: countColor, color: 'white', borderRadius: 10,
                    fontSize: '0.65rem', fontWeight: 700, padding: '1px 6px', minWidth: 18, textAlign: 'center',
                }}>{count}</span>
            )}
        </button>
    );

    return (
        <div style={{
            background: 'white', border: '1px solid var(--border-gray)',
            borderRadius: 14, overflow: 'hidden', display: 'flex', flexDirection: 'column',
            boxShadow: '0 4px 20px rgba(0,0,0,0.04)',
        }}>
            <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border-gray)' }}>
                <div style={{ fontWeight: 700, color: 'var(--text-primary)', fontSize: '0.95rem' }}>Issue Ledger</div>
                <div style={{ color: 'var(--text-muted)', fontSize: '0.78rem', marginTop: 2 }}>
                    Every change and flag, explained.
                </div>
            </div>

            <div style={{ display: 'flex', borderBottom: '1px solid var(--border-gray)' }}>
                {tabBtn('issues', 'Issues', allIssues.length,
                    citation_issues.some(i => i.severity === 'error') ? '#DC2626' : '#D97706')}
                {tabBtn('changes', 'Applied', changes_applied.length, '#059669')}
            </div>

            <div style={{ flex: 1, overflowY: 'auto', maxHeight: 700, padding: '16px' }}>
                {tab === 'issues' && (
                    allIssues.length === 0
                        ? <Empty label="No issues found ✓" />
                        : allIssues.map((issue, i) => (
                            <IssueRow
                                key={i}
                                severity={issue.severity}
                                code={issue.code}
                                message={issue.message}
                                location={'location' in issue ? (issue as { location?: string }).location : undefined}
                            />
                        ))
                )}

                {tab === 'changes' && (
                    changes_applied.length === 0
                        ? <Empty label="No corrections were applied" />
                        : changes_applied.map((c, i) => (
                            <div key={i} style={{
                                padding: '10px 14px', borderRadius: 8, marginBottom: 6,
                                background: 'rgba(5,150,105,0.05)', border: '1px solid rgba(5,150,105,0.12)',
                                display: 'flex', gap: 8, alignItems: 'baseline', fontSize: '0.88rem',
                            }}>
                                <span style={{ color: '#059669', fontWeight: 700, flexShrink: 0 }}>✓</span>
                                <span style={{ color: 'var(--text-primary)', lineHeight: 1.5 }}>{c}</span>
                            </div>
                        ))
                )}
            </div>
        </div>
    );
}

function IssueRow({ severity, code, message, location }: {
    severity: string; code?: string; message: string; location?: string;
}) {
    const isErr = severity === 'error';
    return (
        <div className="issue-card" style={{
            padding: '14px 16px', borderRadius: 10, marginBottom: 8,
            background: 'white', border: '1px solid var(--border-gray)',
            borderLeft: `3px solid ${isErr ? '#EF4444' : '#F59E0B'}`,
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                <span style={{
                    fontSize: '0.65rem', fontWeight: 700, padding: '1px 7px',
                    borderRadius: 10, color: 'white',
                    background: isErr ? '#EF4444' : '#F59E0B',
                }}>{isErr ? 'ERROR' : 'WARN'}</span>
                {code && <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontFamily: 'monospace' }}>{code}</span>}
            </div>
            <div style={{ fontSize: '0.88rem', color: 'var(--text-primary)', lineHeight: 1.5 }}>{message}</div>
            {location && <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: 4 }}>📍 {location}</div>}
        </div>
    );
}

function Empty({ label }: { label: string }) {
    return (
        <div style={{ textAlign: 'center', padding: '32px 16px', color: 'var(--text-muted)', fontSize: '0.88rem' }}>
            {label}
        </div>
    );
}

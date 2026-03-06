'use client';

import { useRef, useMemo } from 'react';
import * as diff from 'diff';
import ReactMarkdown from 'react-markdown';

interface Props {
    original: string;
    formatted: string;
}

export default function DiffViewer({ original, formatted }: Props) {
    const leftRef = useRef<HTMLDivElement>(null);
    const rightRef = useRef<HTMLDivElement>(null);
    const syncing = useRef<'left' | 'right' | null>(null);

    const sync = (from: 'left' | 'right') => {
        if (syncing.current && syncing.current !== from) return;
        syncing.current = from;
        const a = from === 'left' ? leftRef.current : rightRef.current;
        const b = from === 'left' ? rightRef.current : leftRef.current;
        if (a && b) b.scrollTop = a.scrollTop;
        setTimeout(() => { syncing.current = null; }, 50);
    };

    const changes = useMemo(() => {
        if (!original || !formatted) return [];
        return diff.diffWords(original, formatted);
    }, [original, formatted]);

    const renderOriginalDiff = () => {
        if (!original) return <span style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>No content</span>;
        return changes.map((part, i) => {
            if (part.added) return null;
            return (
                <span key={i} style={{
                    backgroundColor: part.removed ? 'rgba(239,68,68,0.06)' : 'transparent',
                    color: part.removed ? '#ef4444' : 'inherit',
                    textDecoration: part.removed ? 'line-through' : 'none',
                    borderRadius: 2,
                }}>{part.value}</span>
            );
        });
    };

    const renderFormattedDiff = () => {
        if (!formatted) return <span style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>No output yet</span>;
        return changes.map((part, i) => {
            if (part.removed) return null;
            return (
                <span key={i} style={{
                    backgroundColor: part.added ? 'rgba(20,184,166,0.08)' : 'transparent',
                    color: part.added ? '#0d9488' : 'inherit',
                    borderRadius: 2,
                }}>{part.value}</span>
            );
        });
    };

    const pane: React.CSSProperties = {
        overflowY: 'auto',
        maxHeight: 800,
        padding: '28px 32px',
        fontFamily: '"Libre Baskerville", "Times New Roman", Georgia, serif',
        fontSize: '1rem',
        lineHeight: 1.85,
        whiteSpace: 'pre-wrap',
        wordBreak: 'break-word',
        color: 'var(--text-primary)',
    };

    const header: React.CSSProperties = {
        padding: '12px 20px',
        fontSize: '0.72rem',
        fontWeight: 600,
        letterSpacing: '0.08em',
        textTransform: 'uppercase',
        borderBottom: '1px solid var(--border-gray)',
        display: 'flex',
        alignItems: 'center',
        gap: 8,
    };

    return (
        <div style={{
            background: 'white', border: '1px solid var(--border-gray)',
            borderRadius: 14, overflow: 'hidden',
            boxShadow: '0 4px 20px rgba(0,0,0,0.04)',
        }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1px 1fr' }}>
                {/* Original */}
                <div>
                    <div style={{ ...header, color: 'var(--text-muted)', background: '#fafbfc' }}>
                        <span style={{ width: 7, height: 7, borderRadius: '50%', background: '#cbd5e1', display: 'inline-block' }} />
                        Original
                    </div>
                    <div ref={leftRef} style={pane} onScroll={() => sync('left')}>
                        {renderOriginalDiff()}
                    </div>
                </div>

                <div style={{ background: 'var(--border-gray)' }} />

                {/* Formatted */}
                <div>
                    <div style={{ ...header, color: 'var(--primary)', background: 'rgba(15,118,110,0.02)' }}>
                        <span style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--primary)', display: 'inline-block' }} />
                        Formatted Output
                    </div>
                    <div
                        ref={rightRef} className="manuscript-preview"
                        style={{ ...pane, background: 'rgba(15,118,110,0.01)', whiteSpace: 'normal' }}
                        onScroll={() => sync('right')}
                    >
                        {formatted ? (
                            <ReactMarkdown
                                components={{
                                    p: ({ children }) => {
                                        if (typeof children !== 'string') return <p>{children}</p>;
                                        const parts = children.split(/([\[\(][\d, A-Za-z\.]+[\]\)])/g);
                                        return (
                                            <p>
                                                {parts.map((part, i) => {
                                                    const isCitation = /^(\[[\d, ]+\]|\([A-Za-z\s]+et al\.,\s\d{4}\)|\([A-Za-z\s]+,\s\d{4}\))$/.test(part);
                                                    return isCitation ? (
                                                        <span key={i} className="highlight-citation">{part}</span>
                                                    ) : part;
                                                })}
                                            </p>
                                        );
                                    }
                                }}
                            >{formatted}</ReactMarkdown>
                        ) : (
                            <span style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>No output yet</span>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

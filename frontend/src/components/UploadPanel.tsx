'use client';

import { useRef, useState } from 'react';

interface Props {
    file: File | null;
    style: string;
    customGuidelines: string;
    onFileChange: (f: File) => void;
    onStyleChange: (s: string) => void;
    onGuidelinesChange: (g: string) => void;
    onFormat: () => void;
}

const STYLES = ['APA', 'IEEE', 'Vancouver', 'Custom'];

export default function UploadPanel({
    file, style, customGuidelines,
    onFileChange, onStyleChange, onGuidelinesChange, onFormat,
}: Props) {
    const inputRef = useRef<HTMLInputElement>(null);
    const [loading, setLoading] = useState(false);

    const handleAction = () => {
        setLoading(true);
        onFormat();
    };

    return (
        <div style={{
            width: '100%', maxWidth: 780, margin: '0 auto',
            background: 'white', borderRadius: 16,
            border: '1px solid var(--border-gray)',
            boxShadow: '0 16px 48px rgba(0,0,0,0.08)',
            padding: 28,
            transition: 'box-shadow 0.3s, transform 0.3s',
        }}
            onMouseEnter={(e) => {
                e.currentTarget.style.boxShadow = '0 20px 60px rgba(0,0,0,0.12)';
                e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
                e.currentTarget.style.boxShadow = '0 16px 48px rgba(0,0,0,0.08)';
                e.currentTarget.style.transform = 'translateY(0)';
            }}
        >
            <div style={{
                display: 'flex', flexWrap: 'wrap',
                gap: 12, alignItems: 'stretch',
            }}>
                {/* File Input */}
                <div
                    onClick={() => inputRef.current?.click()}
                    style={{
                        flex: '1 1 280px', display: 'flex', alignItems: 'center',
                        justifyContent: 'space-between', gap: 12,
                        background: '#f8fafc', border: '1px solid var(--border-gray)',
                        borderRadius: 10, padding: '0 16px', height: 48,
                        cursor: 'pointer', transition: 'border-color 0.15s',
                        fontSize: '0.95rem',
                    }}
                    onMouseEnter={(e) => { e.currentTarget.style.borderColor = 'var(--accent)'; }}
                    onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'var(--border-gray)'; }}
                >
                    <span style={{ color: file ? 'var(--text-primary)' : '#94a3b8', fontWeight: file ? 500 : 400, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {file ? file.name : 'Select manuscript…'}
                    </span>
                    <span style={{
                        background: '#e2e8f0', color: 'var(--text-secondary)',
                        padding: '3px 10px', borderRadius: 6, fontSize: '0.78rem', fontWeight: 600, flexShrink: 0,
                    }}>Browse</span>
                    <input
                        ref={inputRef} type="file" accept=".docx,.pdf,.txt"
                        style={{ display: 'none' }}
                        onChange={(e) => { if (e.target.files?.[0]) onFileChange(e.target.files[0]); }}
                    />
                </div>

                {/* Style Selector */}
                <select
                    value={style}
                    onChange={(e) => onStyleChange(e.target.value)}
                    style={{
                        height: 48, padding: '0 16px', borderRadius: 10,
                        border: '1px solid var(--border-gray)', background: 'white',
                        color: 'var(--text-primary)', fontSize: '0.95rem', fontWeight: 500,
                        outline: 'none', cursor: 'pointer', fontFamily: 'inherit',
                        minWidth: 140,
                    }}
                >
                    {STYLES.map(s => <option key={s} value={s}>{s}</option>)}
                </select>

                {/* CTA Button */}
                <button
                    disabled={!file || loading}
                    onClick={handleAction}
                    style={{
                        height: 48, padding: '0 24px', borderRadius: 10,
                        border: 'none', fontFamily: 'inherit',
                        fontSize: '0.95rem', fontWeight: 600, cursor: !file ? 'not-allowed' : 'pointer',
                        background: !file ? '#e2e8f0' : loading ? '#94a3b8' : 'var(--accent-gradient, linear-gradient(135deg, #0f766e, #14b8a6))',
                        color: !file ? '#94a3b8' : 'white',
                        transition: 'all 0.2s',
                        boxShadow: file && !loading ? '0 4px 14px rgba(15,118,110,0.25)' : 'none',
                        display: 'flex', alignItems: 'center', gap: 8, justifyContent: 'center',
                        flexShrink: 0,
                    }}
                    onMouseEnter={(e) => {
                        if (file && !loading) {
                            e.currentTarget.style.transform = 'translateY(-1px)';
                            e.currentTarget.style.boxShadow = '0 8px 24px rgba(15,118,110,0.35)';
                        }
                    }}
                    onMouseLeave={(e) => {
                        e.currentTarget.style.transform = 'translateY(0)';
                        e.currentTarget.style.boxShadow = file && !loading ? '0 4px 14px rgba(15,118,110,0.25)' : 'none';
                    }}
                >
                    {loading ? (
                        <>
                            <span style={{
                                width: 16, height: 16, borderRadius: '50%',
                                border: '2px solid rgba(255,255,255,0.3)',
                                borderTopColor: 'white',
                                animation: 'spin 0.6s linear infinite',
                                display: 'inline-block',
                            }} />
                            Formatting…
                        </>
                    ) : 'Format Manuscript'}
                </button>
            </div>

            {/* Custom Guidelines */}
            {style === 'Custom' && (
                <div style={{ marginTop: 16 }}>
                    <textarea
                        value={customGuidelines}
                        onChange={(e) => onGuidelinesChange(e.target.value)}
                        placeholder="Paste your journal's formatting guidelines here…"
                        rows={3}
                        style={{
                            width: '100%', fontSize: '0.95rem', padding: 14,
                            border: '1px solid var(--border-gray)', borderRadius: 10,
                            background: '#f8fafc', outline: 'none', fontFamily: 'inherit',
                            resize: 'vertical',
                        }}
                    />
                </div>
            )}
        </div>
    );
}

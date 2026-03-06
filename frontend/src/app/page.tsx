'use client';

import { useState } from 'react';
import UploadPanel from '@/components/UploadPanel';
import ProcessingLog from '@/components/ProcessingLog';
import ComplianceDashboard from '@/components/ComplianceDashboard';
import DiffViewer from '@/components/DiffViewer';
import IssueLedger from '@/components/IssueLedger';
import { formatManuscript, PipelineResult, downloadFormattedFile, downloadFormattedMarkdown } from '@/lib/api';

type Stage = 'upload' | 'processing' | 'results';

const LOG_STEPS = [
  'Parsing document structure...',
  'Building Markdown IR...',
  'Detecting sections (title, abstract, headings)...',
  'Extracting in-text citations...',
  'Extracting reference list entries...',
  'Resolving metadata via CrossRef / OpenAlex...',
  'Loading formatting rules...',
  'Applying formatting engine...',
  'Rendering citations via CSL engine...',
  'Validating citation consistency...',
  'Computing compliance score...',
  'Compiling formatted DOCX...',
];

export default function HomePage() {
  const [stage, setStage] = useState<Stage>('upload');
  const [file, setFile] = useState<File | null>(null);
  const [style, setStyle] = useState('APA');
  const [customGuidelines, setCustomGuidelines] = useState('');
  const [logLines, setLogLines] = useState<string[]>([]);
  const [result, setResult] = useState<PipelineResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFormat = async (overrideStyle?: string | React.MouseEvent) => {
    if (!file) return;
    const formatStyle = typeof overrideStyle === 'string' ? overrideStyle : style;
    setTimeout(() => {
      setStage('processing');
      setLogLines([]);
      setError(null);
    }, 350);

    let stepIdx = 0;
    const interval = setInterval(() => {
      if (stepIdx < LOG_STEPS.length) {
        setLogLines((prev) => [...prev, LOG_STEPS[stepIdx]]);
        stepIdx++;
      } else clearInterval(interval);
    }, 550);

    try {
      const data = await formatManuscript(file, formatStyle, customGuidelines);
      clearInterval(interval);
      setLogLines(LOG_STEPS);
      await new Promise((r) => setTimeout(r, 400));
      setResult(data);
      setStage('results');
    } catch (err: unknown) {
      clearInterval(interval);
      setError(err instanceof Error ? err.message : 'An unexpected error occurred.');
      setStage('upload');
    }
  };

  const handleReset = () => {
    setStage('upload');
    setFile(null);
    setResult(null);
    setError(null);
    setLogLines([]);
  };

  return (
    <div style={{ minHeight: '100vh', background: 'var(--paper-white)', position: 'relative' }}>

      {/* ── Ambient Background (upload only) ─────────────────────────────── */}
      {stage === 'upload' && (
        <div style={{
          position: 'fixed', inset: 0, zIndex: 0, pointerEvents: 'none',
          background: `
            radial-gradient(ellipse 80% 60% at 30% 25%, rgba(15,118,110,0.05), transparent),
            radial-gradient(ellipse 60% 50% at 75% 20%, rgba(26,54,93,0.04), transparent)
          `,
          backgroundColor: '#f8fafc',
        }} />
      )}

      {/* ── Navbar ────────────────────────────────────────────────────────── */}
      <header style={{
        background: 'rgba(255,255,255,0.88)',
        backdropFilter: 'saturate(180%) blur(16px)',
        WebkitBackdropFilter: 'saturate(180%) blur(16px)',
        height: 72,
        display: 'flex',
        alignItems: 'center',
        padding: '0 40px',
        gap: 14,
        position: 'sticky',
        top: 0,
        zIndex: 100,
        borderBottom: '1px solid rgba(0,0,0,0.06)',
      }}>
        {/* Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{
            background: 'var(--accent-gradient)',
            color: '#fff', fontWeight: 800,
            width: 38, height: 38, borderRadius: 10,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '1rem', letterSpacing: '-0.03em',
            boxShadow: '0 2px 8px rgba(15,118,110,0.2)',
          }}>cs</div>
          <span style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)', letterSpacing: '-0.02em' }}>
            CiteSync
          </span>
        </div>

        <span style={{ color: 'var(--text-muted)', fontSize: '0.95rem', fontWeight: 500 }}>
          AI Manuscript Formatter
        </span>

        {/* Results-stage header controls */}
        {stage === 'results' && result && (
          <div style={{ marginLeft: 'auto', display: 'flex', gap: 10, alignItems: 'center' }}>
            <select
              value={style}
              onChange={(e) => { setStyle(e.target.value); handleFormat(e.target.value); }}
              style={{
                background: 'var(--surface)', border: '1px solid var(--border-gray)',
                borderRadius: 8, padding: '10px 16px', color: 'var(--text-primary)',
                fontSize: '0.95rem', outline: 'none', cursor: 'pointer', fontFamily: 'inherit',
                height: 42,
              }}
            >
              <option value="APA">APA</option>
              <option value="IEEE">IEEE</option>
              <option value="Vancouver">Vancouver</option>
            </select>

            <button onClick={handleReset} style={{
              background: 'var(--surface)', border: '1px solid var(--border-gray)',
              borderRadius: 8, padding: '10px 18px', color: 'var(--text-secondary)',
              fontSize: '0.95rem', cursor: 'pointer', fontFamily: 'inherit', fontWeight: 600,
              transition: 'all 0.15s', height: 42,
            }}>← New File</button>

            <div style={{ display: 'flex', borderRadius: 8, overflow: 'hidden', border: '1px solid rgba(15,118,110,0.2)' }}>
              <button onClick={() => downloadFormattedFile(result)} style={{
                background: 'var(--primary)', border: 'none',
                padding: '10px 18px', color: 'white',
                fontSize: '0.95rem', fontWeight: 600, cursor: 'pointer', fontFamily: 'inherit',
                borderRight: '1px solid rgba(255,255,255,0.15)', height: 42,
              }}>⬇ DOCX</button>
              <button onClick={() => downloadFormattedMarkdown(result)} style={{
                background: 'var(--primary)', border: 'none',
                padding: '10px 18px', color: 'white',
                fontSize: '0.95rem', fontWeight: 600, cursor: 'pointer', fontFamily: 'inherit',
                height: 42,
              }}>⬇ MD</button>
            </div>
          </div>
        )}
      </header>

      {/* ── Upload Stage ────────────────────────────────────────────────── */}
      {stage === 'upload' && (
        <div className="fade-in-up" style={{
          maxWidth: 1100, margin: '0 auto', padding: '0 24px',
          minHeight: 'calc(100vh - 72px)', display: 'flex', flexDirection: 'column',
          alignItems: 'center', justifyContent: 'center',
          position: 'relative', zIndex: 1,
        }}>
          <div style={{ textAlign: 'center', marginBottom: 40 }}>
            <h1 style={{
              fontSize: 'clamp(2.8rem, 5vw, 4.2rem)', fontWeight: 800,
              color: 'var(--text-primary)', letterSpacing: '-0.03em', lineHeight: 1.1,
              marginBottom: 16,
            }}>
              Format your manuscript.<br />
              <span style={{
                background: 'var(--accent-gradient)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
              }}>In seconds.</span>
            </h1>
            <p style={{
              color: 'var(--text-muted)', fontSize: '1.15rem',
              maxWidth: 580, margin: '0 auto', lineHeight: 1.7,
            }}>
              Upload a research paper, select a citation style, and download a
              submission-ready DOCX with a compliance score.
            </p>
          </div>

          {error && (
            <div style={{
              background: '#FEF2F2', border: '1px solid #FECACA',
              borderRadius: 12, padding: '12px 16px',
              marginBottom: 24, color: 'var(--error-red)', fontSize: '0.9rem',
              width: '100%', maxWidth: 780, textAlign: 'center',
            }}>⚠ {error}</div>
          )}

          <UploadPanel
            file={file} style={style} customGuidelines={customGuidelines}
            onFileChange={setFile} onStyleChange={setStyle}
            onGuidelinesChange={setCustomGuidelines} onFormat={handleFormat}
          />

          {/* Trust badges */}
          <div style={{
            display: 'flex', gap: 32, marginTop: 48, alignItems: 'center',
            color: 'var(--text-muted)', fontSize: '0.8rem', fontWeight: 500,
          }}>
            <span>✓ APA · IEEE · Vancouver</span>
            <span>✓ AI-Powered</span>
            <span>✓ Compliance Scoring</span>
          </div>
        </div>
      )}

      {/* ── Processing Stage ──────────────────────────────────────────── */}
      {stage === 'processing' && (
        <div className="fade-in-up" style={{
          maxWidth: 1100, margin: '0 auto', padding: '0 24px',
          minHeight: 'calc(100vh - 64px)', display: 'flex',
          alignItems: 'center', justifyContent: 'center',
        }}>
          <ProcessingLog lines={logLines} total={LOG_STEPS.length} />
        </div>
      )}

      {/* ── Results Stage ────────────────────────────────────────────── */}
      {stage === 'results' && result && (
        <div className="fade-in-up" style={{
          maxWidth: 1600, margin: '0 auto',
          padding: '32px 32px 64px',
        }}>
          <ComplianceDashboard compliance={result.compliance} style={style} ai_active={result.ai_active} />

          <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr 440px',
            gap: 24,
            marginTop: 24,
          }}>
            <DiffViewer original={result.original_text} formatted={result.formatted_text} />
            <IssueLedger compliance={result.compliance} />
          </div>
        </div>
      )}
    </div>
  );
}

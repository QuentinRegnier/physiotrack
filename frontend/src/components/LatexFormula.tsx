import React, { useMemo } from 'react';
import katex from 'katex';
import 'katex/dist/katex.min.css';

interface LatexFormulaProps {
  latex: string;
  fallback?: string;
}

export const LatexFormula: React.FC<LatexFormulaProps> = ({ latex, fallback }) => {
  const html = useMemo(() => {
    if (!latex.trim()) return '';
    try {
      return katex.renderToString(latex, {
        displayMode: true,
        output: 'html',
        throwOnError: false,
        strict: false,
        trust: false,
      });
    } catch {
      return '';
    }
  }, [latex]);

  if (!html) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white px-4 py-3 text-center font-mono text-xs text-slate-800 shadow-2xs overflow-x-auto">
        {fallback || latex || '—'}
      </div>
    );
  }

  return (
    <div
      className="rounded-xl border border-slate-200 bg-white px-5 py-4 text-slate-900 shadow-2xs overflow-x-auto [&_.katex-display]:my-0 [&_.katex]:text-[1.1rem]"
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
};

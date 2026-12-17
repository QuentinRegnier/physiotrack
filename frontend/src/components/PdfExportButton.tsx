import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { FileDown, Loader2 } from 'lucide-react';
import { downloadFile } from '../services/api';

export type PdfSection = 'full' | 'labs' | 'measurements' | 'body_composition' | 'cardiovascular';

interface PdfExportButtonProps {
  section: PdfSection;
  label?: string;
  className?: string;
}

export const PdfExportButton: React.FC<PdfExportButtonProps> = ({
  section,
  label,
  className = '',
}) => {
  const { i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const defaultLabel = isFr ? 'Exporter en PDF' : 'Export PDF';

  const handleClick = async () => {
    setBusy(true);
    setError(null);
    const lang = isFr ? 'fr' : 'en';
    const filename =
      section === 'full'
        ? `physiotrack-report-${lang}.pdf`
        : `physiotrack-${section}-${lang}.pdf`;
    try {
      await downloadFile(`/export/pdf?lang=${lang}&section=${section}`, filename);
    } catch (err) {
      setError((err as Error).message || (isFr ? 'Échec de génération du PDF' : 'PDF export failed'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="inline-flex flex-col items-end gap-1">
      <button
        type="button"
        onClick={handleClick}
        disabled={busy}
        className={`inline-flex items-center gap-1.5 rounded-xl border border-navy-900 bg-white px-3.5 py-2 text-xs font-semibold text-navy-900 shadow-2xs hover:bg-navy-900 hover:text-white transition-colors disabled:opacity-50 ${className}`}
      >
        {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <FileDown className="h-3.5 w-3.5" />}
        {busy ? (isFr ? 'Génération...' : 'Generating...') : label || defaultLabel}
      </button>
      {error && <span className="text-[11px] text-red-600">{error}</span>}
    </div>
  );
};

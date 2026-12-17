import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { CheckCircle2, ChevronLeft, ChevronRight, X } from 'lucide-react';
import { apiRequest } from '../services/api';

interface Props {
  open: boolean;
  onClose: () => void;
  onCompleted: () => void;
}

export const OnboardingWizard: React.FC<Props> = ({ open, onClose, onCompleted }) => {
  const { t } = useTranslation();
  const [step, setStep] = useState(1);
  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  // Step 1: Profile
  const [dob, setDob] = useState('');
  const [sex, setSex] = useState('not_provided');
  const [heightCm, setHeightCm] = useState('');
  const [escRegion, setEscRegion] = useState('low');
  const [smoking, setSmoking] = useState('not_provided');

  // Step 2: Anthropometry
  const [weightKg, setWeightKg] = useState('');
  const [waistCm, setWaistCm] = useState('');
  const [hipCm, setHipCm] = useState('');

  // Step 3: Body Comp
  const [bcMethod, setBcMethod] = useState('renpho_morphoscan_base');
  const [bfPct, setBfPct] = useState('');
  const [smmKg, setSmmKg] = useState('');

  // Step 4: Labs
  const [hba1c, setHba1c] = useState('');
  const [glucose, setGlucose] = useState('');
  const [tg, setTg] = useState('');
  const [hdl, setHdl] = useState('');
  const [tc, setTc] = useState('');

  // Step 5: Clinical
  const [diabetes, setDiabetes] = useState('not_provided');
  const [htn, setHtn] = useState('not_provided');
  const [priorCvd, setPriorCvd] = useState('not_provided');

  // Step 6: Cardiovascular
  const [sbp, setSbp] = useState('');
  const [dbp, setDbp] = useState('');
  const [rhr, setRhr] = useState('');

  if (!open) return null;
  const nowIso = new Date().toISOString();

  const handleSaveStep = async () => {
    setErr(null);
    setSaving(true);
    try {
      if (step === 1) {
        await apiRequest('/profile', {
          method: 'PUT',
          body: JSON.stringify({
            date_of_birth: dob || null,
            biological_sex: sex,
            height_cm: heightCm ? parseFloat(heightCm) : null,
            european_risk_region: escRegion,
            smoking_status: smoking,
          }),
        });
      } else if (step === 2) {
        if (weightKg) {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({ measurement_type: 'weight', value: parseFloat(weightKg), unit: 'kg', measured_at: nowIso }),
          });
        }
        if (waistCm) {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({ measurement_type: 'waist_circumference', value: parseFloat(waistCm), unit: 'cm', measured_at: nowIso }),
          });
        }
        if (hipCm) {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({ measurement_type: 'hip_circumference', value: parseFloat(hipCm), unit: 'cm', measured_at: nowIso }),
          });
        }
      } else if (step === 3 && (bfPct || smmKg)) {
        await apiRequest('/body-composition', {
          method: 'POST',
          body: JSON.stringify({
            measured_at: nowIso,
            method_type: bcMethod,
            origin_kind: bcMethod === 'dxa' || bcMethod === 'mri' ? 'clinically_measured' : 'device_estimate',
            source_category: bcMethod === 'dxa' || bcMethod === 'mri' ? 'MEDICAL' : 'DEVICE',
            total_body_mass_kg: weightKg ? parseFloat(weightKg) : null,
            body_fat_percentage: bfPct ? parseFloat(bfPct) : null,
            skeletal_muscle_mass_kg: smmKg ? parseFloat(smmKg) : null,
          }),
        });
      } else if (step === 4) {
        const entries: Array<[string, string, string, string]> = [
          ['glycemic_metabolic', 'hba1c', hba1c, '%'],
          ['glycemic_metabolic', 'fasting_glucose', glucose, 'mmol/L'],
          ['lipid_profile', 'triglycerides', tg, 'mmol/L'],
          ['lipid_profile', 'hdl_cholesterol', hdl, 'mmol/L'],
          ['lipid_profile', 'total_cholesterol', tc, 'mmol/L'],
        ];
        for (const [cat, code, val, unit] of entries) {
          if (val) {
            await apiRequest('/labs', {
              method: 'POST',
              body: JSON.stringify({
                category: cat,
                marker_code: code,
                value: parseFloat(val),
                unit,
                collected_at: nowIso,
                fasting_status: code === 'hba1c' ? 'not_provided' : 'yes',
              }),
            });
          }
        }
      } else if (step === 5) {
        await apiRequest('/profile', {
          method: 'PUT',
          body: JSON.stringify({
            diabetes_status: diabetes,
            hypertension_status: htn,
            prior_cvd_status: priorCvd,
          }),
        });
      } else if (step === 6) {
        if (sbp) {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({ measurement_type: 'systolic_bp', value: parseFloat(sbp), unit: 'mmHg', measured_at: nowIso }),
          });
        }
        if (dbp) {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({ measurement_type: 'diastolic_bp', value: parseFloat(dbp), unit: 'mmHg', measured_at: nowIso }),
          });
        }
        if (rhr) {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({ measurement_type: 'resting_heart_rate', value: parseFloat(rhr), unit: 'bpm', measured_at: nowIso }),
          });
        }
      } else if (step === 7) {
        await apiRequest('/assessment/run', { method: 'POST' });
        await apiRequest('/optimization/run', { method: 'POST' });
        onCompleted();
        onClose();
        return;
      }
      setStep((s) => Math.min(7, s + 1));
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : t('common.error'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/65 p-4 backdrop-blur-xs">
      <div className="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-slate-200 overflow-hidden">
        <div className="flex items-center justify-between bg-navy-900 px-6 py-4 text-white">
          <div>
            <h2 className="text-lg font-bold">{t('onboarding.title')}</h2>
            <p className="text-xs text-slate-300 mt-0.5">{t(`onboarding.step${step}`)} ({step}/7)</p>
          </div>
          <button type="button" onClick={onClose} className="rounded-lg p-1.5 hover:bg-white/10">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="h-1.5 w-full bg-slate-100">
          <div className="h-full bg-teal-600 transition-all" style={{ width: `${(step / 7) * 100}%` }} />
        </div>

        <div className="p-6 space-y-4 max-h-[70vh] overflow-y-auto">
          <p className="rounded-lg bg-slate-50 border border-slate-200 p-3 text-xs text-slate-600">
            {t('onboarding.subtitle')}
          </p>
          {err && <div className="rounded-lg bg-red-50 border border-red-200 p-3 text-xs text-red-700">{err}</div>}

          {step === 1 && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <label className="text-xs font-medium text-slate-700">
                {t('profile.dob')}
                <input type="date" value={dob} onChange={(e) => setDob(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('profile.biologicalSex')}
                <select value={sex} onChange={(e) => setSex(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white">
                  <option value="not_provided">{t('discrete.not_provided')}</option>
                  <option value="male">{t('discrete.male')}</option>
                  <option value="female">{t('discrete.female')}</option>
                  <option value="intersex">{t('discrete.intersex')}</option>
                  <option value="unknown">{t('discrete.unknown')}</option>
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('profile.heightCm')}
                <input type="number" step="0.1" placeholder="e.g. 178" value={heightCm} onChange={(e) => setHeightCm(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('profile.escRegion')}
                <select value={escRegion} onChange={(e) => setEscRegion(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white">
                  <option value="not_provided">{t('discrete.not_provided')}</option>
                  <option value="low">{t('discrete.low')}</option>
                  <option value="moderate">{t('discrete.moderate')}</option>
                  <option value="high">{t('discrete.high')}</option>
                  <option value="very_high">{t('discrete.very_high')}</option>
                  <option value="non_european">{t('discrete.non_european')}</option>
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 sm:col-span-2">
                {t('profile.smoking')}
                <select value={smoking} onChange={(e) => setSmoking(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white">
                  <option value="not_provided">{t('discrete.not_provided')}</option>
                  <option value="never">{t('discrete.never')}</option>
                  <option value="former">{t('discrete.former')}</option>
                  <option value="current">{t('discrete.current')}</option>
                  <option value="unknown">{t('discrete.unknown')}</option>
                </select>
              </label>
            </div>
          )}

          {step === 2 && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <label className="text-xs font-medium text-slate-700">
                {t('measurements.types.weight')} (kg)
                <input type="number" step="0.1" value={weightKg} onChange={(e) => setWeightKg(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('measurements.types.waist_circumference')} (cm)
                <input type="number" step="0.1" value={waistCm} onChange={(e) => setWaistCm(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('measurements.types.hip_circumference')} (cm)
                <input type="number" step="0.1" value={hipCm} onChange={(e) => setHipCm(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
            </div>
          )}

          {step === 3 && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <label className="text-xs font-medium text-slate-700 sm:col-span-3">
                {t('bodyComp.method')}
                <select value={bcMethod} onChange={(e) => setBcMethod(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white">
                  <option value="renpho_morphoscan_base">{t('bodyComp.methods.renpho_morphoscan_base')}</option>
                  <option value="bia_other">{t('bodyComp.methods.bia_other')}</option>
                  <option value="dxa">{t('bodyComp.methods.dxa')}</option>
                  <option value="mri">{t('bodyComp.methods.mri')}</option>
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('bodyComp.bodyFatPct')}
                <input type="number" step="0.1" value={bfPct} onChange={(e) => setBfPct(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('bodyComp.smm')}
                <input type="number" step="0.1" value={smmKg} onChange={(e) => setSmmKg(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
            </div>
          )}

          {step === 4 && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <label className="text-xs font-medium text-slate-700">
                HbA1c (%)
                <input type="number" step="0.1" value={hba1c} onChange={(e) => setHba1c(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                Fasting Glucose (mmol/L)
                <input type="number" step="0.05" value={glucose} onChange={(e) => setGlucose(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                Triglycerides (mmol/L)
                <input type="number" step="0.05" value={tg} onChange={(e) => setTg(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                HDL-C (mmol/L)
                <input type="number" step="0.05" value={hdl} onChange={(e) => setHdl(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                Total Cholesterol (mmol/L)
                <input type="number" step="0.05" value={tc} onChange={(e) => setTc(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
            </div>
          )}

          {step === 5 && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              {[
                ['profile.diabetes', diabetes, setDiabetes],
                ['profile.hypertension', htn, setHtn],
                ['profile.priorCvd', priorCvd, setPriorCvd],
              ].map(([labelKey, val, setter]) => (
                <label key={labelKey as string} className="text-xs font-medium text-slate-700">
                  {t(labelKey as string)}
                  <select
                    value={val as string}
                    onChange={(e) => (setter as (v: string) => void)(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
                  >
                    <option value="not_provided">{t('discrete.not_provided')}</option>
                    <option value="no">{t('discrete.no')}</option>
                    <option value="yes">{t('discrete.yes')}</option>
                    <option value="unknown">{t('discrete.unknown')}</option>
                  </select>
                </label>
              ))}
            </div>
          )}

          {step === 6 && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <label className="text-xs font-medium text-slate-700">
                {t('cardio.sbp')}
                <input type="number" value={sbp} onChange={(e) => setSbp(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('cardio.dbp')}
                <input type="number" value={dbp} onChange={(e) => setDbp(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('cardio.rhr')}
                <input type="number" value={rhr} onChange={(e) => setRhr(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </label>
            </div>
          )}

          {step === 7 && (
            <div className="rounded-xl border border-teal-200 bg-teal-50 p-5 text-center space-y-2">
              <CheckCircle2 className="mx-auto h-10 w-10 text-teal-600" />
              <h3 className="font-bold text-slate-900">{t('onboarding.step7')}</h3>
              <p className="text-xs text-slate-600">{t('app.disclaimerFull')}</p>
            </div>
          )}
        </div>

        <div className="flex items-center justify-between border-t border-slate-200 bg-slate-50 px-6 py-3.5">
          <button
            type="button"
            disabled={step === 1 || saving}
            onClick={() => setStep((s) => Math.max(1, s - 1))}
            className="inline-flex items-center gap-1 rounded-lg px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-200 disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" /> {t('onboarding.back')}
          </button>
          <div className="flex items-center gap-2">
            {step < 7 && (
              <button
                type="button"
                onClick={() => setStep((s) => Math.min(7, s + 1))}
                className="rounded-lg px-3 py-2 text-xs font-medium text-slate-500 hover:bg-slate-200"
              >
                {t('onboarding.skip')}
              </button>
            )}
            <button
              type="button"
              disabled={saving}
              onClick={handleSaveStep}
              className="inline-flex items-center gap-1.5 rounded-lg bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
            >
              {step === 7 ? t('onboarding.finish') : t('onboarding.next')}
              {step < 7 && <ChevronRight className="h-4 w-4" />}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Calendar, FileHeart, Pill, PlusCircle, Trash2 } from 'lucide-react';
import { apiRequest } from '../services/api';
import { formatDate } from '../i18n';

interface ClinicalRecord {
  id: string;
  record_type: string;
  condition_name: string;
  diagnosis_status: string;
  onset_date: string | null;
  clinician_or_institution: string | null;
  notes: string | null;
}

interface MedicationRecord {
  id: string;
  name: string;
  drug_class: string | null;
  dose: string | null;
  frequency: string | null;
  is_active: boolean;
  start_date: string | null;
  notes: string | null;
}

interface MedicalEventRecord {
  id: string;
  event_type: string;
  title: string;
  event_date: string;
  description: string | null;
}

export const ClinicalPage: React.FC = () => {
  const { t } = useTranslation();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'records' | 'meds' | 'events'>('records');

  // Clinical Record form
  const [recordType, setRecordType] = useState('diagnosis');
  const [conditionName, setConditionName] = useState('');
  const [diagStatus, setDiagStatus] = useState('diagnosed');
  const [onsetDate, setOnsetDate] = useState('');
  const [clinician, setClinician] = useState('');
  const [recNotes, setRecNotes] = useState('');

  // Medication form
  const [medName, setMedName] = useState('');
  const [drugClass, setDrugClass] = useState('');
  const [dose, setDose] = useState('');
  const [frequency, setFrequency] = useState('');
  const [medStart, setMedStart] = useState('');
  const [medNotes, setMedNotes] = useState('');

  // Event form
  const [eventType, setEventType] = useState('medication_change');
  const [eventTitle, setEventTitle] = useState('');
  const [eventDate, setEventDate] = useState(() => new Date().toISOString().slice(0, 16));
  const [eventDesc, setEventDesc] = useState('');

  const recordsQ = useQuery({
    queryKey: ['clinical-records'],
    queryFn: () => apiRequest<ClinicalRecord[]>('/clinical-records'),
  });
  const medsQ = useQuery({
    queryKey: ['medications'],
    queryFn: () => apiRequest<MedicationRecord[]>('/medications'),
  });
  const eventsQ = useQuery({
    queryKey: ['medical-events'],
    queryFn: () => apiRequest<MedicalEventRecord[]>('/medical-events'),
  });

  const addRecordMut = useMutation({
    mutationFn: () =>
      apiRequest('/clinical-records', {
        method: 'POST',
        body: JSON.stringify({
          record_type: recordType,
          condition_name: conditionName,
          diagnosis_status: diagStatus,
          onset_date: onsetDate || null,
          clinician_or_institution: clinician || null,
          notes: recNotes || null,
        }),
      }),
    onSuccess: () => {
      setConditionName('');
      setRecNotes('');
      qc.invalidateQueries({ queryKey: ['clinical-records'] });
    },
  });

  const delRecordMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/clinical-records/${id}`, { method: 'DELETE' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['clinical-records'] }),
  });

  const addMedMut = useMutation({
    mutationFn: () =>
      apiRequest('/medications', {
        method: 'POST',
        body: JSON.stringify({
          name: medName,
          drug_class: drugClass || null,
          dose: dose || null,
          frequency: frequency || null,
          start_date: medStart || null,
          is_active: true,
          notes: medNotes || null,
        }),
      }),
    onSuccess: () => {
      setMedName('');
      setDose('');
      setMedNotes('');
      qc.invalidateQueries({ queryKey: ['medications'] });
    },
  });

  const delMedMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/medications/${id}`, { method: 'DELETE' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['medications'] }),
  });

  const addEventMut = useMutation({
    mutationFn: () =>
      apiRequest('/medical-events', {
        method: 'POST',
        body: JSON.stringify({
          event_type: eventType,
          title: eventTitle,
          event_date: new Date(eventDate).toISOString(),
          description: eventDesc || null,
        }),
      }),
    onSuccess: () => {
      setEventTitle('');
      setEventDesc('');
      qc.invalidateQueries({ queryKey: ['medical-events'] });
    },
  });

  const delEventMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/medical-events/${id}`, { method: 'DELETE' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['medical-events'] }),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('clinical.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('clinical.subtitle')}</p>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3">
        <button
          type="button"
          onClick={() => setTab('records')}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-semibold ${
            tab === 'records' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          <FileHeart className="h-4 w-4" />
          {t('clinical.recordsTab')} ({recordsQ.data?.length || 0})
        </button>
        <button
          type="button"
          onClick={() => setTab('meds')}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-semibold ${
            tab === 'meds' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          <Pill className="h-4 w-4" />
          {t('clinical.medsTab')} ({medsQ.data?.length || 0})
        </button>
        <button
          type="button"
          onClick={() => setTab('events')}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-semibold ${
            tab === 'events' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          <Calendar className="h-4 w-4" />
          {t('clinical.eventsTab')} ({eventsQ.data?.length || 0})
        </button>
      </div>

      {/* Tab 1: Clinical Records */}
      {tab === 'records' && (
        <div className="space-y-5">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!conditionName.trim()) return;
              addRecordMut.mutate();
            }}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
          >
            <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
              <label className="text-xs font-medium text-slate-700">
                {t('clinical.recordType')}
                <select
                  value={recordType}
                  onChange={(e) => setRecordType(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="diagnosis">Diagnosis</option>
                  <option value="allergy">Allergy</option>
                  <option value="procedure">Procedure</option>
                  <option value="family_history">Family History</option>
                  <option value="clinical_note">Clinical Note</option>
                </select>
              </label>

              <label className="text-xs font-medium text-slate-700">
                {t('clinical.conditionName')}
                <input
                  type="text"
                  required
                  value={conditionName}
                  onChange={(e) => setConditionName(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>

              <label className="text-xs font-medium text-slate-700">
                {t('clinical.diagnosisStatus')}
                <select
                  value={diagStatus}
                  onChange={(e) => setDiagStatus(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="diagnosed">{t('discrete.diagnosed')}</option>
                  <option value="no_diagnosis_known">{t('discrete.no_diagnosis_known')}</option>
                  <option value="under_investigation">{t('discrete.under_investigation')}</option>
                  <option value="unknown">{t('discrete.unknown')}</option>
                  <option value="not_provided">{t('discrete.not_provided')}</option>
                </select>
              </label>

              <label className="text-xs font-medium text-slate-700">
                Onset Date
                <input
                  type="date"
                  value={onsetDate}
                  onChange={(e) => setOnsetDate(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>

              <label className="text-xs font-medium text-slate-700">
                Clinician / Institution
                <input
                  type="text"
                  value={clinician}
                  onChange={(e) => setClinician(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>

              <label className="text-xs font-medium text-slate-700">
                {t('provenance.notes')}
                <input
                  type="text"
                  value={recNotes}
                  onChange={(e) => setRecNotes(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
            </div>
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={addRecordMut.isPending}
                className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800"
              >
                <PlusCircle className="h-4 w-4" />
                {t('clinical.save')}
              </button>
            </div>
          </form>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-2.5">
            {!recordsQ.data?.length ? (
              <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
            ) : (
              recordsQ.data.map((rec) => (
                <div key={rec.id} className="flex items-start justify-between gap-3 rounded-lg border border-slate-200 p-3.5 text-xs">
                  <div>
                    <div className="font-bold text-slate-900">
                      {rec.condition_name}{' '}
                      <span className="ml-1 rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-600">
                        {rec.record_type}
                      </span>
                    </div>
                    <div className="mt-0.5 text-slate-600">
                      {t(`discrete.${rec.diagnosis_status}`, { defaultValue: rec.diagnosis_status })}
                      {rec.onset_date ? ` · ${formatDate(rec.onset_date)}` : ''}
                      {rec.clinician_or_institution ? ` · ${rec.clinician_or_institution}` : ''}
                    </div>
                    {rec.notes && <p className="mt-1 text-slate-500">{rec.notes}</p>}
                  </div>
                  <button
                    type="button"
                    onClick={() => delRecordMut.mutate(rec.id)}
                    className="rounded p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Tab 2: Medications */}
      {tab === 'meds' && (
        <div className="space-y-5">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!medName.trim()) return;
              addMedMut.mutate();
            }}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
          >
            <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
              <label className="text-xs font-medium text-slate-700">
                {t('clinical.medName')}
                <input
                  type="text"
                  required
                  value={medName}
                  onChange={(e) => setMedName(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('clinical.drugClass')}
                <input
                  type="text"
                  value={drugClass}
                  onChange={(e) => setDrugClass(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('clinical.dose')}
                <input
                  type="text"
                  placeholder="e.g. 20 mg"
                  value={dose}
                  onChange={(e) => setDose(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700">
                Frequency
                <input
                  type="text"
                  placeholder="e.g. 1x daily"
                  value={frequency}
                  onChange={(e) => setFrequency(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700">
                Start Date
                <input
                  type="date"
                  value={medStart}
                  onChange={(e) => setMedStart(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('provenance.notes')}
                <input
                  type="text"
                  value={medNotes}
                  onChange={(e) => setMedNotes(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
            </div>
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={addMedMut.isPending}
                className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800"
              >
                <PlusCircle className="h-4 w-4" />
                {t('clinical.save')}
              </button>
            </div>
          </form>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-2.5">
            {!medsQ.data?.length ? (
              <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
            ) : (
              medsQ.data.map((m) => (
                <div key={m.id} className="flex items-start justify-between gap-3 rounded-lg border border-slate-200 p-3.5 text-xs">
                  <div>
                    <div className="font-bold text-slate-900">
                      {m.name} {m.dose ? `(${m.dose})` : ''}
                    </div>
                    <div className="mt-0.5 text-slate-600">
                      {[m.drug_class, m.frequency, m.start_date ? formatDate(m.start_date) : null]
                        .filter(Boolean)
                        .join(' · ') || '—'}
                    </div>
                    {m.notes && <p className="mt-1 text-slate-500">{m.notes}</p>}
                  </div>
                  <button
                    type="button"
                    onClick={() => delMedMut.mutate(m.id)}
                    className="rounded p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Tab 3: Timeline Annotations */}
      {tab === 'events' && (
        <div className="space-y-5">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!eventTitle.trim()) return;
              addEventMut.mutate();
            }}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
          >
            <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
              <label className="text-xs font-medium text-slate-700">
                {t('clinical.eventType')}
                <select
                  value={eventType}
                  onChange={(e) => setEventType(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="medication_change">Medication Change</option>
                  <option value="medical_consultation">Medical Consultation</option>
                  <option value="illness_or_injury">Illness / Injury</option>
                  <option value="device_change">Device / Scale Change</option>
                  <option value="other">Other Annotation</option>
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('clinical.eventTitle')}
                <input
                  type="text"
                  required
                  value={eventTitle}
                  onChange={(e) => setEventTitle(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700">
                {t('measurements.date')}
                <input
                  type="datetime-local"
                  required
                  value={eventDate}
                  onChange={(e) => setEventDate(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="text-xs font-medium text-slate-700 sm:col-span-2 lg:col-span-3">
                {t('provenance.notes')}
                <input
                  type="text"
                  value={eventDesc}
                  onChange={(e) => setEventDesc(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
            </div>
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={addEventMut.isPending}
                className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800"
              >
                <PlusCircle className="h-4 w-4" />
                {t('clinical.save')}
              </button>
            </div>
          </form>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-2.5">
            {!eventsQ.data?.length ? (
              <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
            ) : (
              eventsQ.data.map((ev) => (
                <div key={ev.id} className="flex items-start justify-between gap-3 rounded-lg border border-slate-200 p-3.5 text-xs">
                  <div>
                    <div className="font-bold text-slate-900">{ev.title}</div>
                    <div className="mt-0.5 text-slate-500">
                      {formatDate(ev.event_date, true)} · {ev.event_type}
                    </div>
                    {ev.description && <p className="mt-1 text-slate-600">{ev.description}</p>}
                  </div>
                  <button
                    type="button"
                    onClick={() => delEventMut.mutate(ev.id)}
                    className="rounded p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
};

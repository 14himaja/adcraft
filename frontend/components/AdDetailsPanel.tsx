'use client';

import React, { useState } from 'react';
import { ChevronDown, ChevronUp, SlidersHorizontal } from 'lucide-react';
import { AdDetails } from '../lib/types';
import { inputCls, labelCls } from './Dialog';

export interface AdDetailsPanelProps {
  details: AdDetails;
  onChange: (details: AdDetails) => void;
  disabled?: boolean;
}

const TONES = [
  'Professional & Trustworthy',
  'Direct & Conversational',
  'Inspiring & Uplifting',
  'Urgent & Promotional',
  'Playful & Friendly',
];

const GOALS = [
  { value: 'TRAFFIC', label: 'Drive Website Traffic' },
  { value: 'AWARENESS', label: 'Brand Awareness & Reach' },
  { value: 'LEADS', label: 'Lead Generation' },
  { value: 'SALES', label: 'Conversions & Sales' },
];

const LANGUAGES = [
  'English',
  'Hindi',
  'Telugu',
  'Tamil',
  'Kannada',
  'Bengali',
  'Marathi',
  'Gujarati',
  'Spanish',
];

export function AdDetailsPanel({ details, onChange, disabled = false }: AdDetailsPanelProps) {
  const [isOpen, setIsOpen] = useState(false);

  const update = (field: keyof AdDetails, val: unknown) => {
    onChange({
      ...details,
      [field]: val,
    });
  };

  return (
    <div className="rounded-2xl border border-[#EDE6DD] dark:border-white/10 bg-white/70 dark:bg-white/5 overflow-hidden transition-all">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        disabled={disabled}
        aria-expanded={isOpen}
        aria-controls="ad-details-form"
        className="w-full px-4 py-3 flex items-center justify-between text-left hover:bg-[#FDF9F5] dark:hover:bg-white/5 transition-colors cursor-pointer"
      >
        <div className="flex items-center gap-2">
          <SlidersHorizontal className="w-4 h-4 text-[#F26D5B]" />
          <span className="text-xs font-bold text-[#1E1815] dark:text-white">
            More Details (Optional)
          </span>
          <span className="text-[11px] text-[#9C8F85] dark:text-slate-400">
            — Product, URL, tone, language, budget & duration
          </span>
        </div>

        {isOpen ? (
          <ChevronUp className="w-4 h-4 text-[#7A6C63] dark:text-slate-400" />
        ) : (
          <ChevronDown className="w-4 h-4 text-[#7A6C63] dark:text-slate-400" />
        )}
      </button>

      {isOpen && (
        <div id="ad-details-form" className="p-4 pt-2 border-t border-[#EDE6DD] dark:border-white/10 space-y-3.5">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label htmlFor="detail-product" className={labelCls}>
                Product or Offer
              </label>
              <input
                id="detail-product"
                type="text"
                placeholder="e.g. 50% discount on first month of coding boot camp"
                value={details.product_or_offer ?? ''}
                disabled={disabled}
                onChange={(e) => update('product_or_offer', e.target.value)}
                className={inputCls}
              />
            </div>

            <div>
              <label htmlFor="detail-url" className={labelCls}>
                Landing Page / Website Link
              </label>
              <input
                id="detail-url"
                type="url"
                placeholder="https://example.com/bootcamp"
                value={details.website_link ?? ''}
                disabled={disabled}
                onChange={(e) => update('website_link', e.target.value)}
                className={inputCls}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label htmlFor="detail-language" className={labelCls}>
                Language
              </label>
              <select
                id="detail-language"
                value={details.language ?? 'English'}
                disabled={disabled}
                onChange={(e) => update('language', e.target.value)}
                className={inputCls}
              >
                {LANGUAGES.map((lang) => (
                  <option key={lang} value={lang}>
                    {lang}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="detail-tone" className={labelCls}>
                Tone
              </label>
              <select
                id="detail-tone"
                value={details.tone ?? TONES[0]}
                disabled={disabled}
                onChange={(e) => update('tone', e.target.value)}
                className={inputCls}
              >
                {TONES.map((tone) => (
                  <option key={tone} value={tone}>
                    {tone}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="detail-goal" className={labelCls}>
                Campaign Goal
              </label>
              <select
                id="detail-goal"
                value={details.goal ?? 'TRAFFIC'}
                disabled={disabled}
                onChange={(e) => update('goal', e.target.value)}
                className={inputCls}
              >
                {GOALS.map((g) => (
                  <option key={g.value} value={g.value}>
                    {g.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label htmlFor="detail-budget" className={labelCls}>
                Daily Budget (₹)
              </label>
              <input
                id="detail-budget"
                type="number"
                min="50"
                step="50"
                placeholder="100"
                value={details.daily_budget ?? ''}
                disabled={disabled}
                onChange={(e) => update('daily_budget', e.target.value ? Number(e.target.value) : undefined)}
                className={inputCls}
              />
            </div>

            <div>
              <label htmlFor="detail-duration" className={labelCls}>
                Duration (Days)
              </label>
              <input
                id="detail-duration"
                type="number"
                min="1"
                max="90"
                placeholder="7"
                value={details.duration_days ?? ''}
                disabled={disabled}
                onChange={(e) => update('duration_days', e.target.value ? Number(e.target.value) : undefined)}
                className={inputCls}
              />
            </div>

            <div>
              <label htmlFor="detail-audience" className={labelCls}>
                Audience Hints
              </label>
              <input
                id="detail-audience"
                type="text"
                placeholder="e.g. college students, young professionals"
                value={details.audience_hints ?? ''}
                disabled={disabled}
                onChange={(e) => update('audience_hints', e.target.value)}
                className={inputCls}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

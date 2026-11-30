'use client';

import React, { useEffect, useState } from 'react';
import { Check } from 'lucide-react';
import { PlatformLogo } from './PlatformIcons';
import { PlatformSpec, getPlatformSpecs } from '../lib/api';

const STORAGE_KEY = 'adcraft_selected_platforms';

const DEFAULT_SPECS: PlatformSpec[] = [
  {
    id: 'instagram',
    name: 'Instagram',
    badge: 'IG',
    description: 'Visual feed & stories, creator-centric',
    aspect_ratios: ['1:1', '4:5'],
    default_ratio: '1:1',
    text_limits: {
      headline: { recommended: 40, max: 40 },
      primary_text: { recommended: 125, max: 2200 },
      description: { recommended: 30, max: 30 },
    },
    cta_options: ['LEARN_MORE', 'SHOP_NOW', 'SIGN_UP', 'CONTACT_US', 'BOOK_NOW'],
    media_requirements: { max_image_mb: 8, min_width: 500 },
    rules: ['Headline max 40 chars', 'Image required (1:1 or 4:5)', 'CTA button required'],
    coming_soon: false,
    supports_paid_publishing: true,
  },
  {
    id: 'facebook',
    name: 'Facebook',
    badge: 'FB',
    description: 'Desktop & mobile feed, broad reach',
    aspect_ratios: ['1.91:1', '1:1'],
    default_ratio: '1.91:1',
    text_limits: {
      headline: { recommended: 27, max: 40 },
      primary_text: { recommended: 125, max: 250 },
      description: { recommended: 27, max: 30 },
    },
    cta_options: ['LEARN_MORE', 'SHOP_NOW', 'SIGN_UP', 'CONTACT_US', 'GET_OFFER'],
    media_requirements: { max_image_mb: 30, min_width: 600 },
    rules: ['Primary text rec <= 125 chars', 'Headline rec <= 27 chars', 'Link description optional'],
    coming_soon: false,
    supports_paid_publishing: false,
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    badge: 'LI',
    description: 'Professional audience & decision-makers',
    aspect_ratios: ['1.91:1', '1:1'],
    default_ratio: '1.91:1',
    text_limits: {
      headline: { recommended: 70, max: 200 },
      primary_text: { recommended: 150, max: 600 },
      description: { recommended: 100, max: 300 },
    },
    cta_options: ['LEARN_MORE', 'APPLY_NOW', 'SIGN_UP', 'REGISTER', 'DOWNLOAD'],
    media_requirements: { max_image_mb: 5, min_width: 400 },
    rules: ['Introductory text rec <= 150 chars', 'Headline rec <= 70 chars', 'Professional tone recommended'],
    coming_soon: false,
    supports_paid_publishing: false,
  },
  {
    id: 'x',
    name: 'X (Twitter)',
    badge: 'X',
    description: 'Real-time conversation & trends',
    aspect_ratios: ['16:9', '1:1'],
    default_ratio: '16:9',
    text_limits: {
      primary_text: { recommended: 280, max: 280 },
    },
    cta_options: ['VISIT_SITE', 'LEARN_MORE'],
    media_requirements: { max_image_mb: 5 },
    rules: ['Text max 280 chars'],
    coming_soon: true,
    supports_paid_publishing: false,
  },
  {
    id: 'pinterest',
    name: 'Pinterest',
    badge: 'PIN',
    description: 'Discovery & visual inspiration',
    aspect_ratios: ['2:3', '1:1'],
    default_ratio: '2:3',
    text_limits: {
      headline: { recommended: 100, max: 100 },
      primary_text: { recommended: 500, max: 500 },
    },
    cta_options: ['VISIT_SITE'],
    media_requirements: { max_image_mb: 20 },
    rules: ['2:3 vertical aspect ratio recommended'],
    coming_soon: true,
    supports_paid_publishing: false,
  },
  {
    id: 'reddit',
    name: 'Reddit',
    badge: 'RD',
    description: 'Community-driven discussions & interest niches',
    aspect_ratios: ['1.91:1', '1:1'],
    default_ratio: '1.91:1',
    text_limits: {
      headline: { recommended: 300, max: 300 },
    },
    cta_options: ['LEARN_MORE', 'SIGN_UP'],
    media_requirements: { max_image_mb: 20 },
    rules: ['Headline max 300 chars'],
    coming_soon: true,
    supports_paid_publishing: false,
  },
];

export interface PlatformPickerProps {
  selected: string[];
  onChange: (platforms: string[]) => void;
  disabled?: boolean;
}

export function PlatformPicker({ selected, onChange, disabled = false }: PlatformPickerProps) {
  const [specs, setSpecs] = useState<PlatformSpec[]>(DEFAULT_SPECS);

  useEffect(() => {
    getPlatformSpecs()
      .then((data) => {
        if (data && data.length > 0) {
          setSpecs(data);
        }
      })
      .catch(() => {
        // Fallback to DEFAULT_SPECS on error
      });
  }, []);

  const togglePlatform = (id: string, comingSoon?: boolean) => {
    if (disabled || comingSoon) return;
    const isSelected = selected.includes(id);

    let next: string[];
    if (isSelected) {
      // Must keep at least 1 platform selected
      if (selected.length <= 1) return;
      next = selected.filter((p) => p !== id);
    } else {
      next = [...selected, id];
    }

    onChange(next);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch {
      // Storage unavailable
    }
  };

  return (
    <div role="group" aria-label="Target ad platforms" className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="text-xs font-bold uppercase tracking-wider text-[#7A6C63] dark:text-slate-400">
          Target Platforms ({selected.length} selected)
        </label>
        <span className="text-[11px] text-[#9C8F85] dark:text-slate-500">Pick 1 or more</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5">
        {specs.map((spec) => {
          const isSelected = selected.includes(spec.id);
          const isComingSoon = Boolean(spec.coming_soon);

          return (
            <button
              key={spec.id}
              type="button"
              role="checkbox"
              aria-checked={isSelected}
              disabled={disabled || isComingSoon}
              onClick={() => togglePlatform(spec.id, isComingSoon)}
              className={`p-3 rounded-2xl border text-left transition-all relative flex flex-col justify-between ${
                isComingSoon
                  ? 'bg-slate-50 dark:bg-white/[0.02] border-slate-200 dark:border-white/5 opacity-50 cursor-not-allowed'
                  : isSelected
                    ? 'bg-[#FEECE7] dark:bg-[#F26D5B]/15 border-[#F26D5B] shadow-xs'
                    : 'bg-white dark:bg-white/5 border-[#EDE6DD] dark:border-white/10 hover:border-[#F26D5B]/50 cursor-pointer'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <PlatformLogo platform={spec.id} className="w-6 h-6 flex-shrink-0" />
                  <div>
                    <h4 className="text-xs font-bold text-[#1E1815] dark:text-white leading-tight">
                      {spec.name}
                    </h4>
                    <p className="text-[10px] text-[#7A6C63] dark:text-slate-400 line-clamp-1">
                      {spec.description}
                    </p>
                  </div>
                </div>

                {isComingSoon ? (
                  <span className="text-[9px] font-bold px-1.5 py-0.5 rounded-full bg-slate-200 dark:bg-white/10 text-slate-600 dark:text-slate-300 uppercase">
                    Soon
                  </span>
                ) : (
                  <div
                    className={`w-4 h-4 rounded-md border flex items-center justify-center flex-shrink-0 ${
                      isSelected
                        ? 'bg-[#F26D5B] border-[#F26D5B] text-white'
                        : 'border-[#CCC3B8] dark:border-white/20 bg-white dark:bg-black/20'
                    }`}
                  >
                    {isSelected && <Check className="w-3 h-3 stroke-[3]" />}
                  </div>
                )}
              </div>

              {/* Requirement chips */}
              <div className="mt-2 pt-2 border-t border-[#EDE6DD]/50 dark:border-white/5 flex flex-wrap gap-1">
                {spec.aspect_ratios?.map((ratio) => (
                  <span
                    key={ratio}
                    className="text-[9px] font-semibold px-1.5 py-0.5 rounded-md bg-white/70 dark:bg-white/5 border border-[#EDE6DD] dark:border-white/10 text-[#6E6058] dark:text-slate-300"
                  >
                    {ratio}
                  </span>
                ))}
                {spec.text_limits?.headline && (
                  <span className="text-[9px] font-semibold px-1.5 py-0.5 rounded-md bg-white/70 dark:bg-white/5 border border-[#EDE6DD] dark:border-white/10 text-[#6E6058] dark:text-slate-300">
                    Title &le;{spec.text_limits.headline.recommended}
                  </span>
                )}
                {spec.text_limits?.primary_text && (
                  <span className="text-[9px] font-semibold px-1.5 py-0.5 rounded-md bg-white/70 dark:bg-white/5 border border-[#EDE6DD] dark:border-white/10 text-[#6E6058] dark:text-slate-300">
                    Text &le;{spec.text_limits.primary_text.recommended}
                  </span>
                )}
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export function loadSavedPlatforms(fallback: string[] = ['instagram', 'facebook', 'linkedin']): string[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed) && parsed.length > 0) {
      return parsed;
    }
  } catch {
    // ignore
  }
  return fallback;
}

'use client';

import React, { useState } from 'react';
import { X, Sparkles, RefreshCw, AlertCircle, CheckCircle, VideoOff, Send } from 'lucide-react';
import { PlatformAd, PlatformSpec, updatePlatformAd, generatePlatformImage, Campaign } from '../lib/api';
import { inputCls, labelCls, btnPrimary, btnSecondary, ErrorBox, errorMessage } from './Dialog';
import { PlatformLogo } from './PlatformIcons';

export interface PlatformAdEditorProps {
  campaignId: string;
  platform: string;
  spec?: PlatformSpec;
  ad: PlatformAd;
  isOpen: boolean;
  onClose: () => void;
  onSaved: (campaign: Campaign) => void;
  onPublishInstagram?: () => void;
}

export function PlatformAdEditor({
  campaignId,
  platform,
  spec,
  ad,
  isOpen,
  onClose,
  onSaved,
  onPublishInstagram,
}: PlatformAdEditorProps) {
  const [headline, setHeadline] = useState(ad.headline || '');
  const [primaryText, setPrimaryText] = useState(ad.primary_text || '');
  const [description, setDescription] = useState(ad.description || '');
  const [cta, setCta] = useState(ad.call_to_action || 'LEARN_MORE');
  const [aspectRatio, setAspectRatio] = useState(ad.aspect_ratio || spec?.default_ratio || '1:1');
  const [imagePrompt, setImagePrompt] = useState(ad.image_prompt || '');
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const platformName = spec?.name ?? (platform.charAt(0).toUpperCase() + platform.slice(1));
  const textLimits = spec?.text_limits ?? {};

  const headlineLimit = textLimits.headline ?? { recommended: 40, max: 40 };
  const primaryLimit = textLimits.primary_text ?? { recommended: 125, max: 2200 };
  const descLimit = textLimits.description ?? { recommended: 30, max: 30 };

  const getCounterColor = (len: number, limits: { recommended: number; max: number }) => {
    if (len > limits.max) return 'text-rose-600 font-bold';
    if (len > limits.recommended) return 'text-amber-600 font-semibold';
    return 'text-emerald-600 font-medium';
  };

  const handleSave = async () => {
    setBusy('Saving platform ad…');
    setError(null);
    try {
      const updated = await updatePlatformAd(campaignId, platform, {
        headline,
        primary_text: primaryText,
        description,
        call_to_action: cta,
        aspect_ratio: aspectRatio,
      });
      onSaved(updated);
      onClose();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(null);
    }
  };

  const handleRegenerateImage = async () => {
    setBusy('Regenerating image for ' + platformName + '…');
    setError(null);
    try {
      const updated = await generatePlatformImage(campaignId, platform, imagePrompt || undefined);
      onSaved(updated);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(null);
    }
  };

  const isInstagram = platform === 'instagram';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-4 bg-black/60 backdrop-blur-sm">
      <div
        role="dialog"
        aria-modal="true"
        aria-label={`Edit ${platformName} ad`}
        className="bg-white dark:bg-[#111827] text-[#1E1815] dark:text-white w-full max-w-2xl max-h-[90vh] rounded-3xl border border-[#EDE6DD] dark:border-white/10 shadow-2xl flex flex-col overflow-hidden"
      >
        {/* Header */}
        <div className="px-6 py-4 border-b border-[#EDE6DD] dark:border-white/10 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <PlatformLogo platform={platform} className="w-7 h-7" />
            <div>
              <h3 className="text-base font-bold leading-tight">Edit {platformName} Ad</h3>
              <p className="text-xs text-[#7A6C63] dark:text-slate-400">
                Customized for {platformName} layout and audience specs
              </p>
            </div>
          </div>

          <button
            type="button"
            aria-label="Close"
            onClick={onClose}
            className="w-8 h-8 rounded-full border border-[#EDE6DD] dark:border-white/10 flex items-center justify-center text-[#7A6C63] hover:text-[#1E1815] dark:hover:text-white cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Form Body */}
        <div className="p-6 overflow-y-auto space-y-5 flex-1">
          <ErrorBox message={error} />

          {/* Primary Text */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label htmlFor="editor-primary-text" className={labelCls}>
                Primary Text / Caption
              </label>
              <span className={`text-xs ${getCounterColor(primaryText.length, primaryLimit)}`}>
                {primaryText.length} / rec {primaryLimit.recommended} (max {primaryLimit.max})
              </span>
            </div>
            <textarea
              id="editor-primary-text"
              rows={4}
              value={primaryText}
              onChange={(e) => setPrimaryText(e.target.value)}
              className={inputCls}
              placeholder={`Write your ${platformName} ad text...`}
            />
          </div>

          {/* Headline */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label htmlFor="editor-headline" className={labelCls}>
                Headline
              </label>
              <span className={`text-xs ${getCounterColor(headline.length, headlineLimit)}`}>
                {headline.length} / rec {headlineLimit.recommended} (max {headlineLimit.max})
              </span>
            </div>
            <input
              id="editor-headline"
              type="text"
              value={headline}
              onChange={(e) => setHeadline(e.target.value)}
              className={inputCls}
              placeholder="Short punchy headline"
            />
          </div>

          {/* Description (if platform supports it) */}
          {platform !== 'instagram' && (
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label htmlFor="editor-desc" className={labelCls}>
                  Link Description
                </label>
                <span className={`text-xs ${getCounterColor(description.length, descLimit)}`}>
                  {description.length} / rec {descLimit.recommended} (max {descLimit.max})
                </span>
              </div>
              <input
                id="editor-desc"
                type="text"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className={inputCls}
                placeholder="Optional link description"
              />
            </div>
          )}

          {/* Call to Action and Aspect Ratio row */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label htmlFor="editor-cta" className={labelCls}>
                Call to Action Button
              </label>
              <select
                id="editor-cta"
                value={cta}
                onChange={(e) => setCta(e.target.value)}
                className={inputCls}
              >
                {(spec?.cta_options ?? ['LEARN_MORE', 'SIGN_UP', 'SHOP_NOW']).map((opt) => (
                  <option key={opt} value={opt}>
                    {opt.replace(/_/g, ' ')}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1.5">
              <label htmlFor="editor-ratio" className={labelCls}>
                Aspect Ratio
              </label>
              <select
                id="editor-ratio"
                value={aspectRatio}
                onChange={(e) => setAspectRatio(e.target.value)}
                className={inputCls}
              >
                {(spec?.aspect_ratios ?? ['1:1', '1.91:1']).map((r) => (
                  <option key={r} value={r}>
                    {r} {r === spec?.default_ratio ? '(Default)' : ''}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Video format disabled option */}
          <div className="p-3 rounded-2xl border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-white/[0.02] flex items-center justify-between">
            <div className="flex items-center gap-2 text-xs text-[#7A6C63] dark:text-slate-400">
              <VideoOff className="w-4 h-4 text-slate-400" />
              <span>Video Ad Creative</span>
            </div>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-200 dark:bg-white/10 text-slate-600 dark:text-slate-300 uppercase">
              Coming soon
            </span>
          </div>

          {/* Image Prompt & Regeneration */}
          <div className="space-y-2 pt-2 border-t border-[#EDE6DD] dark:border-white/10">
            <div className="flex items-center justify-between">
              <label htmlFor="editor-image-prompt" className={labelCls}>
                Image Prompt for {platformName}
              </label>
              <button
                type="button"
                disabled={Boolean(busy)}
                onClick={handleRegenerateImage}
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#F26D5B] hover:text-[#E05C4A] cursor-pointer disabled:opacity-50"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                <span>Regenerate Image</span>
              </button>
            </div>
            <input
              id="editor-image-prompt"
              type="text"
              value={imagePrompt}
              onChange={(e) => setImagePrompt(e.target.value)}
              className={inputCls}
              placeholder="Describe the image concept..."
            />
          </div>
        </div>

        {/* Footer Actions */}
        <div className="px-6 py-4 border-t border-[#EDE6DD] dark:border-white/10 bg-[#FAF8F5] dark:bg-white/[0.02] flex flex-wrap items-center justify-between gap-3">
          {/* Publish action for this platform */}
          <div>
            {isInstagram ? (
              <button
                type="button"
                onClick={() => {
                  onClose();
                  onPublishInstagram?.();
                }}
                className={btnPrimary}
              >
                <Send className="w-3.5 h-3.5" />
                <span>Publish to Instagram</span>
              </button>
            ) : (
              <button
                type="button"
                disabled
                title="Publishing for this platform is not supported yet"
                className="px-4 py-2 rounded-xl bg-slate-200 dark:bg-white/10 text-slate-500 dark:text-slate-400 text-xs font-bold cursor-not-allowed"
              >
                Ads for this platform are saved as drafts. Publishing is coming.
              </button>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              disabled={Boolean(busy)}
              onClick={onClose}
              className={btnSecondary}
            >
              Cancel
            </button>
            <button
              type="button"
              disabled={Boolean(busy)}
              onClick={handleSave}
              className={btnPrimary}
            >
              {busy ? (
                <span className="flex items-center gap-2">
                  <span className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Saving…
                </span>
              ) : (
                'Save Changes'
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

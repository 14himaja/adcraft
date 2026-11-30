'use client';

import React, { useState } from 'react';
import { Lightbulb, Edit3, Image as ImageIcon } from 'lucide-react';
import { Campaign, PlatformAd, PlatformSpec, updateCampaign } from '../lib/api';
import { PlatformLogo } from './PlatformIcons';
import { PlatformStatusChip, RequirementsPanel } from './RequirementsPanel';
import { InstagramFeedPreview } from './InstagramFeedPreview';
import { FacebookFeedPreview } from './FacebookFeedPreview';
import { LinkedInFeedPreview } from './LinkedInFeedPreview';
import { PlatformAdEditor } from './PlatformAdEditor';
import { btnSecondary } from './Dialog';

export interface PlatformAdResultsProps {
  campaign: Campaign;
  specs?: PlatformSpec[];
  onCampaignUpdated: (updated: Campaign) => void;
  onPublishInstagram?: () => void;
}

export function PlatformAdResults({
  campaign,
  specs = [],
  onCampaignUpdated,
  onPublishInstagram,
}: PlatformAdResultsProps) {
  const platforms = campaign.platforms && campaign.platforms.length > 0
    ? campaign.platforms
    : Object.keys(campaign.platform_ads ?? { instagram: {} });

  const [activePlatform, setActivePlatform] = useState<string>(platforms[0] ?? 'instagram');
  const [editorOpen, setEditorOpen] = useState(false);

  const ad: PlatformAd | undefined = campaign.platform_ads?.[activePlatform];
  const statusObj = campaign.platform_status?.[activePlatform];
  const spec = specs.find((s) => s.id === activePlatform);

  const activeVariantIdx = ad?.selected_variant ?? 0;
  const currentVariant = ad?.variants?.[activeVariantIdx] ?? {
    headline: ad?.headline ?? campaign.variants?.[0]?.headline ?? '',
    primary_text: ad?.primary_text ?? campaign.variants?.[0]?.primary_text ?? '',
    description: ad?.description ?? campaign.variants?.[0]?.description ?? '',
    call_to_action: ad?.call_to_action ?? campaign.variants?.[0]?.call_to_action ?? 'LEARN_MORE',
  };

  const handleSelectVariant = async (idx: number) => {
    if (!ad) return;
    const variant = ad.variants?.[idx];
    if (!variant) return;

    const nextPlatformAds = {
      ...(campaign.platform_ads ?? {}),
      [activePlatform]: {
        ...ad,
        selected_variant: idx,
        headline: variant.headline,
        primary_text: variant.primary_text,
        description: variant.description,
        call_to_action: variant.call_to_action,
      },
    };

    onCampaignUpdated({
      ...campaign,
      platform_ads: nextPlatformAds,
    });
  };

  const renderPreview = () => {
    const imageUrl = ad?.image_url ?? campaign.image_url;
    const ratio = ad?.aspect_ratio ?? (activePlatform === 'instagram' ? '1:1' : '1.91:1');

    if (activePlatform === 'facebook') {
      return (
        <FacebookFeedPreview
          headline={currentVariant.headline}
          primary_text={currentVariant.primary_text}
          description={currentVariant.description}
          call_to_action={currentVariant.call_to_action}
          image_url={imageUrl}
          aspect_ratio={ratio}
        />
      );
    }

    if (activePlatform === 'linkedin') {
      return (
        <LinkedInFeedPreview
          headline={currentVariant.headline}
          primary_text={currentVariant.primary_text}
          call_to_action={currentVariant.call_to_action}
          image_url={imageUrl}
          aspect_ratio={ratio}
        />
      );
    }

    return (
      <InstagramFeedPreview
        headline={currentVariant.headline}
        primary_text={currentVariant.primary_text}
        call_to_action={currentVariant.call_to_action}
        image_url={imageUrl}
        aspect_ratio={ratio}
        hashtags={campaign.selected_hashtags ?? []}
      />
    );
  };

  return (
    <div className="space-y-5">
      {/* Platform Selector Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b border-[#EDE6DD] dark:border-white/10 pb-3">
        {platforms.map((p) => {
          const isActive = p === activePlatform;
          const pStatus = campaign.platform_status?.[p]?.status;

          return (
            <button
              key={p}
              type="button"
              onClick={() => setActivePlatform(p)}
              className={`flex items-center gap-2 px-4 py-2 rounded-2xl border text-xs font-bold transition-all cursor-pointer ${
                isActive
                  ? 'bg-white dark:bg-white/10 border-[#F26D5B] text-[#F26D5B] shadow-xs'
                  : 'bg-[#FAF8F5] dark:bg-white/5 border-[#EDE6DD] dark:border-white/10 text-[#6E6058] dark:text-slate-300 hover:border-[#F26D5B]/40'
              }`}
            >
              <PlatformLogo platform={p} className="w-5 h-5 flex-shrink-0" />
              <span className="capitalize">{p}</span>
              <PlatformStatusChip status={pStatus} />
            </button>
          );
        })}
      </div>

      {/* Main Grid: Preview on Left, Platform Info & Controls on Right */}
      <div className="grid grid-cols-1 md:grid-cols-[340px_1fr] gap-6 items-start">
        {/* Left: Native Preview & Media Status */}
        <div className="space-y-3 flex flex-col items-center">
          {renderPreview()}

          {/* Media Status Badge */}
          <div className="w-full max-w-[340px] px-3 py-2 rounded-xl bg-slate-50 dark:bg-white/5 border border-[#EDE6DD] dark:border-white/10 flex items-center justify-between text-xs">
            <span className="flex items-center gap-1.5 text-[#6E6058] dark:text-slate-300">
              <ImageIcon className="w-4 h-4 text-[#F26D5B]" />
              <span>Media: {ad?.aspect_ratio ?? '1:1'} ratio</span>
            </span>
            <span className="font-semibold text-emerald-600 dark:text-emerald-400">
              {ad?.image_id || campaign.image_id ? 'Image Ready' : 'Needs Image'}
            </span>
          </div>
        </div>

        {/* Right: Platform Angle, Variants & Requirements */}
        <div className="space-y-4">
          {/* Header row with Edit Button */}
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold capitalize text-[#1E1815] dark:text-white">
                {activePlatform} Ad Creative
              </h3>
              <p className="text-xs text-[#7A6C63] dark:text-slate-400">
                Custom copy angle & layout designed for {activePlatform}
              </p>
            </div>

            <button
              type="button"
              onClick={() => setEditorOpen(true)}
              className={btnSecondary}
            >
              <Edit3 className="w-3.5 h-3.5" />
              <span>Edit {activePlatform} Ad</span>
            </button>
          </div>

          {/* Why this angle note */}
          {ad?.why_angle && (
            <div className="p-3.5 rounded-2xl bg-[#FFF8F0] dark:bg-amber-950/20 border border-[#FAD9CD] dark:border-amber-800/30 flex items-start gap-2.5">
              <Lightbulb className="w-4 h-4 text-[#F26D5B] flex-shrink-0 mt-0.5" />
              <div>
                <h4 className="text-xs font-bold text-[#9E3922] dark:text-amber-300">
                  Why this angle for {activePlatform}:
                </h4>
                <p className="text-xs text-[#6E6058] dark:text-slate-300 mt-0.5 leading-relaxed">
                  {ad.why_angle}
                </p>
              </div>
            </div>
          )}

          {/* Variant Selector */}
          {ad?.variants && ad.variants.length > 1 && (
            <div className="space-y-2">
              <label className="text-xs font-bold uppercase tracking-wider text-[#7A6C63] dark:text-slate-400">
                Angle Variations ({ad.variants.length})
              </label>
              <div className="flex flex-wrap gap-2">
                {ad.variants.map((v, i) => {
                  const isSelected = i === activeVariantIdx;
                  return (
                    <button
                      key={i}
                      type="button"
                      aria-pressed={isSelected}
                      onClick={() => handleSelectVariant(i)}
                      className={`px-3 py-1.5 rounded-xl border text-xs font-semibold cursor-pointer transition-all ${
                        isSelected
                          ? 'bg-[#FEECE7] dark:bg-[#F26D5B]/20 border-[#F26D5B] text-[#F26D5B]'
                          : 'bg-white dark:bg-white/5 border-[#EDE6DD] dark:border-white/10 text-[#6E6058] dark:text-slate-300 hover:border-[#F26D5B]/50'
                      }`}
                    >
                      <span>Variant {i + 1}: </span>
                      <span className="font-normal truncate max-w-[150px] inline-block align-bottom">
                        {v.headline}
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Requirements Checklist Panel */}
          <RequirementsPanel
            platformStatus={statusObj}
            title={`${activePlatform.toUpperCase()} Spec Requirements`}
          />
        </div>
      </div>

      {/* Editor Modal */}
      {ad && (
        <PlatformAdEditor
          campaignId={campaign.id}
          platform={activePlatform}
          spec={spec}
          ad={ad}
          isOpen={editorOpen}
          onClose={() => setEditorOpen(false)}
          onSaved={(updated) => onCampaignUpdated(updated)}
          onPublishInstagram={onPublishInstagram}
        />
      )}
    </div>
  );
}

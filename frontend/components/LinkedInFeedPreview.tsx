'use client';

import React from 'react';
import { ThumbsUp, MessageSquare, Repeat2, Send, ImageIcon, MoreHorizontal } from 'lucide-react';
import { AdImage } from './AdImage';

export interface LinkedInFeedPreviewProps {
  headline?: string;
  primary_text?: string;
  call_to_action?: string;
  image_url?: string | null;
  aspect_ratio?: string;
  company_name?: string;
  website_domain?: string;
}

export function formatLiCta(cta?: string) {
  if (!cta) return 'Learn more';
  return cta.toLowerCase().replace(/_/g, ' ').replace(/\b\w/g, (m) => m.toUpperCase());
}

export function LinkedInFeedPreview({
  headline = '',
  primary_text = '',
  call_to_action = 'LEARN_MORE',
  image_url,
  aspect_ratio = '1.91:1',
  company_name = 'Your Company',
  website_domain = 'example.com',
}: LinkedInFeedPreviewProps) {
  const isLandscape = aspect_ratio === '1.91:1';

  return (
    <div
      data-testid="linkedin-preview"
      className="w-full max-w-[360px] bg-white dark:bg-[#1D2226] rounded-2xl border border-[#EDE6DD] dark:border-white/10 shadow-lg overflow-hidden flex flex-col font-sans text-black dark:text-white"
    >
      {/* LinkedIn Header */}
      <div className="p-3.5 flex items-start justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-sm bg-[#0A66C2] text-white font-bold flex items-center justify-center text-sm shadow-xs">
            in
          </div>
          <div>
            <h4 className="text-xs font-bold leading-tight">{company_name}</h4>
            <p className="text-[10px] text-black/60 dark:text-white/60">10,420 followers</p>
            <p className="text-[10px] text-black/60 dark:text-white/60">Promoted</p>
          </div>
        </div>

        <button type="button" aria-label="LinkedIn options" className="text-black/60 dark:text-white/60 p-1">
          <MoreHorizontal className="w-4 h-4" />
        </button>
      </div>

      {/* Commentary text above image */}
      {primary_text && (
        <div className="px-3.5 pb-2.5 text-xs text-black/90 dark:text-white/90 leading-relaxed whitespace-pre-wrap">
          {primary_text}
        </div>
      )}

      {/* Image container */}
      <div
        className={`relative w-full bg-[#ECEBED] dark:bg-[#283036] flex items-center justify-center ${
          isLandscape ? 'aspect-[1.91/1]' : 'aspect-square'
        }`}
      >
        {image_url ? (
          <AdImage src={image_url} alt="LinkedIn ad image" fill className="object-cover" />
        ) : (
          <span className="text-xs text-black/60 dark:text-white/60 flex flex-col items-center gap-1.5 p-4 text-center">
            <ImageIcon className="w-8 h-8 opacity-60" />
            No image generated yet
          </span>
        )}
      </div>

      {/* Link and CTA bar below image */}
      <div className="p-3 bg-[#F3F2EE] dark:bg-[#283036] border-t border-[#E0DFDC] dark:border-white/5 flex items-center justify-between gap-3">
        <div className="min-w-0 flex-1 space-y-0.5">
          <h5 className="text-xs font-bold text-black/90 dark:text-white/90 leading-snug line-clamp-2">
            {headline || 'Professional Opportunity'}
          </h5>
          <p className="text-[10px] text-black/60 dark:text-white/60 truncate">
            {website_domain}
          </p>
        </div>

        <button
          type="button"
          className="px-3.5 py-1 rounded-full border border-[#0A66C2] text-[#0A66C2] dark:text-[#70B5F9] dark:border-[#70B5F9] hover:bg-[#0A66C2]/10 text-xs font-bold transition-colors flex-shrink-0"
        >
          {formatLiCta(call_to_action)}
        </button>
      </div>

      {/* Engagement bar */}
      <div className="px-3 py-2 border-t border-[#E0DFDC] dark:border-white/5 flex items-center justify-around text-xs font-semibold text-black/60 dark:text-white/60">
        <button type="button" className="flex items-center gap-1 py-1 px-2 rounded hover:bg-black/5 dark:hover:bg-white/5">
          <ThumbsUp className="w-3.5 h-3.5" />
          <span>Like</span>
        </button>
        <button type="button" className="flex items-center gap-1 py-1 px-2 rounded hover:bg-black/5 dark:hover:bg-white/5">
          <MessageSquare className="w-3.5 h-3.5" />
          <span>Comment</span>
        </button>
        <button type="button" className="flex items-center gap-1 py-1 px-2 rounded hover:bg-black/5 dark:hover:bg-white/5">
          <Repeat2 className="w-3.5 h-3.5" />
          <span>Repost</span>
        </button>
        <button type="button" className="flex items-center gap-1 py-1 px-2 rounded hover:bg-black/5 dark:hover:bg-white/5">
          <Send className="w-3.5 h-3.5" />
          <span>Send</span>
        </button>
      </div>
    </div>
  );
}

'use client';

import React from 'react';
import { Globe, MoreHorizontal, ThumbsUp, MessageSquare, Share2, ImageIcon } from 'lucide-react';
import { AdImage } from './AdImage';

export interface FacebookFeedPreviewProps {
  headline?: string;
  primary_text?: string;
  description?: string;
  call_to_action?: string;
  image_url?: string | null;
  aspect_ratio?: string;
  website_domain?: string;
}

export function formatFbCta(cta?: string) {
  if (!cta) return 'Learn More';
  return cta.toLowerCase().replace(/_/g, ' ').replace(/\b\w/g, (m) => m.toUpperCase());
}

export function FacebookFeedPreview({
  headline = '',
  primary_text = '',
  description = '',
  call_to_action = 'LEARN_MORE',
  image_url,
  aspect_ratio = '1.91:1',
  website_domain = 'YOURWEBSITE.COM',
}: FacebookFeedPreviewProps) {
  const isLandscape = aspect_ratio === '1.91:1';

  return (
    <div
      data-testid="facebook-preview"
      className="w-full max-w-[360px] bg-white dark:bg-[#18191A] rounded-2xl border border-[#EDE6DD] dark:border-white/10 shadow-lg overflow-hidden flex flex-col font-sans text-[#050505] dark:text-[#E4E6EB]"
    >
      {/* Facebook Post Header */}
      <div className="p-3.5 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-full bg-[#1877F2] text-white font-bold flex items-center justify-center text-sm shadow-xs">
            B
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h4 className="text-xs font-bold leading-tight">Your Business</h4>
            </div>
            <div className="flex items-center gap-1 text-[11px] text-[#65676B] dark:text-[#B0B3B8]">
              <span>Sponsored</span>
              <span>·</span>
              <Globe className="w-3 h-3 inline" />
            </div>
          </div>
        </div>
        <button type="button" aria-label="Post options" className="text-[#65676B] dark:text-[#B0B3B8] p-1">
          <MoreHorizontal className="w-4 h-4" />
        </button>
      </div>

      {/* Primary Text above image */}
      {primary_text && (
        <div className="px-3.5 pb-2.5 text-xs text-[#050505] dark:text-[#E4E6EB] leading-relaxed whitespace-pre-wrap">
          {primary_text}
        </div>
      )}

      {/* Image container */}
      <div
        className={`relative w-full bg-[#F0F2F5] dark:bg-[#242526] flex items-center justify-center ${
          isLandscape ? 'aspect-[1.91/1]' : 'aspect-square'
        }`}
      >
        {image_url ? (
          <AdImage src={image_url} alt="Facebook ad image" fill className="object-cover" />
        ) : (
          <span className="text-xs text-[#65676B] dark:text-[#B0B3B8] flex flex-col items-center gap-1.5 p-4 text-center">
            <ImageIcon className="w-8 h-8 opacity-60" />
            No image generated yet
          </span>
        )}
      </div>

      {/* Link metadata card below image */}
      <div className="p-3 bg-[#F0F2F5] dark:bg-[#242526] border-t border-[#E4E6EB] dark:border-white/5 flex items-center justify-between gap-3">
        <div className="min-w-0 flex-1 space-y-0.5">
          <p className="text-[10px] uppercase font-semibold text-[#65676B] dark:text-[#B0B3B8] tracking-wider truncate">
            {website_domain}
          </p>
          <h5 className="text-xs font-bold text-[#050505] dark:text-[#E4E6EB] leading-snug line-clamp-2">
            {headline || 'Your Headline Here'}
          </h5>
          {description && (
            <p className="text-[10px] text-[#65676B] dark:text-[#B0B3B8] line-clamp-1">
              {description}
            </p>
          )}
        </div>

        <button
          type="button"
          className="px-3 py-1.5 rounded-lg bg-[#E4E6EB] dark:bg-[#3A3B3C] text-xs font-bold text-[#050505] dark:text-[#E4E6EB] flex-shrink-0 hover:bg-[#D8DADF] dark:hover:bg-[#4E4F50] transition-colors"
        >
          {formatFbCta(call_to_action)}
        </button>
      </div>

      {/* Facebook Engagement Action Bar */}
      <div className="px-3.5 py-2 border-t border-[#E4E6EB] dark:border-white/5 flex items-center justify-around text-xs font-semibold text-[#65676B] dark:text-[#B0B3B8]">
        <button type="button" className="flex items-center gap-1.5 py-1 px-3 rounded-lg hover:bg-black/5 dark:hover:bg-white/5">
          <ThumbsUp className="w-4 h-4" />
          <span>Like</span>
        </button>
        <button type="button" className="flex items-center gap-1.5 py-1 px-3 rounded-lg hover:bg-black/5 dark:hover:bg-white/5">
          <MessageSquare className="w-4 h-4" />
          <span>Comment</span>
        </button>
        <button type="button" className="flex items-center gap-1.5 py-1 px-3 rounded-lg hover:bg-black/5 dark:hover:bg-white/5">
          <Share2 className="w-4 h-4" />
          <span>Share</span>
        </button>
      </div>
    </div>
  );
}

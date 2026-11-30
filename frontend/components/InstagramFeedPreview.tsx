'use client';

import React from 'react';
import { ArrowRight, Bookmark, Heart, ImageIcon, MessageCircle, Share2 } from 'lucide-react';
import { AdImage } from './AdImage';

export interface InstagramFeedPreviewProps {
  headline?: string;
  primary_text?: string;
  call_to_action?: string;
  image_url?: string | null;
  aspect_ratio?: string;
  hashtags?: string[];
}

export function formatCta(cta?: string) {
  if (!cta) return 'Learn More';
  return cta.toLowerCase().replace(/_/g, ' ').replace(/\b\w/g, (m) => m.toUpperCase());
}

export function InstagramFeedPreview({
  headline = '',
  primary_text = '',
  call_to_action = 'LEARN_MORE',
  image_url,
  aspect_ratio = '1:1',
  hashtags = [],
}: InstagramFeedPreviewProps) {
  const isFourFive = aspect_ratio === '4:5';

  return (
    <div
      data-testid="instagram-preview"
      className="w-full max-w-[320px] bg-white dark:bg-black rounded-3xl border border-[#EDE6DD] dark:border-white/20 shadow-lg overflow-hidden flex flex-col font-sans"
    >
      {/* Header */}
      <div className="px-3.5 py-2.5 flex items-center gap-2.5 border-b border-slate-100 dark:border-white/5">
        <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-[#FD1D1D] via-[#E1306C] to-[#405DE6] p-0.5 flex items-center justify-center">
          <div className="w-full h-full bg-white dark:bg-black rounded-full" />
        </div>
        <div className="min-w-0 flex-1">
          <p className="text-xs font-bold leading-none text-[#1E1815] dark:text-white truncate">your_brand</p>
          <p className="text-[10px] text-[#7A6C63] dark:text-slate-400">Sponsored</p>
        </div>
      </div>

      {/* Media container */}
      <div
        className={`relative w-full bg-slate-100 dark:bg-slate-900 flex items-center justify-center ${
          isFourFive ? 'aspect-[4/5]' : 'aspect-square'
        }`}
      >
        {image_url ? (
          <AdImage src={image_url} alt="Ad image" fill className="object-cover" />
        ) : (
          <span className="text-xs text-[#9C8F85] flex flex-col items-center gap-1.5 p-4 text-center">
            <ImageIcon className="w-8 h-8 opacity-60" />
            No image generated yet
          </span>
        )}
      </div>

      {/* Action / CTA Bar */}
      <div className="px-3 py-2 bg-[#FAF8F5] dark:bg-white/5 border-y border-[#EDE6DD] dark:border-white/5 flex items-center justify-between text-xs font-bold text-[#F26D5B]">
        <span>{formatCta(call_to_action)}</span>
        <ArrowRight className="w-4 h-4" />
      </div>

      {/* Engagement & Caption */}
      <div className="p-3.5 space-y-2">
        <div className="flex items-center justify-between text-[#1E1815] dark:text-white">
          <div className="flex items-center gap-3">
            <Heart className="w-5 h-5 cursor-pointer hover:text-rose-500 transition-colors" />
            <MessageCircle className="w-5 h-5 cursor-pointer hover:text-blue-500 transition-colors" />
            <Share2 className="w-5 h-5 cursor-pointer hover:text-emerald-500 transition-colors" />
          </div>
          <Bookmark className="w-5 h-5 cursor-pointer" />
        </div>

        {headline && <p className="text-xs font-bold text-[#1E1815] dark:text-white leading-tight">{headline}</p>}

        {primary_text && (
          <p className="text-[11px] text-[#5C5047] dark:text-slate-300 leading-relaxed whitespace-pre-wrap line-clamp-4">
            <span className="font-bold text-[#1E1815] dark:text-white mr-1.5">your_brand</span>
            {primary_text}
          </p>
        )}

        {hashtags && hashtags.length > 0 && (
          <p className="text-[11px] text-[#F26D5B] font-medium line-clamp-2">
            {hashtags.join(' ')}
          </p>
        )}
      </div>
    </div>
  );
}

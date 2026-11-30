'use client';

import React from 'react';
import { CheckCircle2, AlertTriangle, XCircle, Info } from 'lucide-react';
import { PlatformCheck, PlatformStatus } from '../lib/types';

export interface RequirementsPanelProps {
  platformStatus?: PlatformStatus;
  checks?: PlatformCheck[];
  title?: string;
}

export function PlatformStatusChip({ status }: { status?: string }) {
  if (status === 'READY') {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-800">
        <CheckCircle2 className="w-3 h-3 text-emerald-600 dark:text-emerald-400" />
        Ready
      </span>
    );
  }

  if (status === 'NEEDS_ATTENTION') {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300 border border-amber-300 dark:border-amber-800">
        <AlertTriangle className="w-3 h-3 text-amber-600 dark:text-amber-400" />
        Needs attention
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-300 dark:border-slate-700">
      <Info className="w-3 h-3 text-slate-500" />
      Draft only
    </span>
  );
}

export function RequirementsPanel({ platformStatus, checks, title = 'Requirements & Spec Rules' }: RequirementsPanelProps) {
  const allChecks = checks ?? platformStatus?.checks ?? [];
  const status = platformStatus?.status;

  return (
    <div className="space-y-2 rounded-2xl border border-[#EDE6DD] dark:border-white/10 bg-white dark:bg-white/5 p-3.5">
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-bold uppercase tracking-wider text-[#7A6C63] dark:text-slate-400">
          {title}
        </h4>
        {status && <PlatformStatusChip status={status} />}
      </div>

      {allChecks.length === 0 ? (
        <p className="text-xs text-[#9C8F85] dark:text-slate-400 italic">No spec checks to display</p>
      ) : (
        <ul className="space-y-1.5 pt-1">
          {allChecks.map((chk, idx) => {
            const isPass = chk.status === 'PASS';
            const isWarn = chk.status === 'WARN';
            const isFail = chk.status === 'FAIL';

            return (
              <li
                key={idx}
                className="flex items-start gap-2 text-xs leading-tight"
              >
                {isPass && <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400 flex-shrink-0 mt-0.5" />}
                {isWarn && <AlertTriangle className="w-4 h-4 text-amber-500 dark:text-amber-400 flex-shrink-0 mt-0.5" />}
                {isFail && <XCircle className="w-4 h-4 text-rose-500 dark:text-rose-400 flex-shrink-0 mt-0.5" />}

                <div className="min-w-0">
                  <span className="font-semibold text-[#1E1815] dark:text-white mr-1.5">
                    {chk.rule}:
                  </span>
                  <span
                    className={
                      isFail
                        ? 'text-rose-700 dark:text-rose-300'
                        : isWarn
                          ? 'text-amber-700 dark:text-amber-300'
                          : 'text-[#6E6058] dark:text-slate-300'
                    }
                  >
                    {chk.message}
                  </span>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

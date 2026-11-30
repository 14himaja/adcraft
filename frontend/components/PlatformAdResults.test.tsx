import React from 'react';
import { describe, it, expect, vi, afterEach } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { PlatformAdResults } from './PlatformAdResults';
import { makeCampaign, mockApi, renderSWR } from '../test/mockApi';

afterEach(() => vi.unstubAllGlobals());

describe('PlatformAdResults', () => {
  const dummyCampaign = makeCampaign({
    platforms: ['instagram', 'facebook', 'linkedin'],
    platform_ads: {
      instagram: {
        headline: 'IG Python Course',
        primary_text: 'Learn Python with mentors on Instagram',
        call_to_action: 'SIGN_UP',
        aspect_ratio: '1:1',
        why_angle: 'Instagram favors visual appeal and creator storytelling.',
        variants: [
          { headline: 'IG Python Course', primary_text: 'Learn Python with mentors on Instagram', description: '', call_to_action: 'SIGN_UP' },
          { headline: 'Code Python Daily', primary_text: 'Hands-on practice every day', description: '', call_to_action: 'LEARN_MORE' },
        ],
        selected_variant: 0,
      },
      facebook: {
        headline: 'FB Tech Career',
        primary_text: 'Comprehensive syllabus for working professionals.',
        description: 'Flexible timings.',
        call_to_action: 'LEARN_MORE',
        aspect_ratio: '1.91:1',
        why_angle: 'Facebook audience appreciates clear curriculum details.',
        variants: [
          { headline: 'FB Tech Career', primary_text: 'Comprehensive syllabus for working professionals.', description: 'Flexible timings.', call_to_action: 'LEARN_MORE' },
        ],
        selected_variant: 0,
      },
    },
    platform_status: {
      instagram: { status: 'READY', checks: [{ rule: 'Text limit', status: 'PASS', message: 'OK' }] },
      facebook: { status: 'DRAFT_ONLY', checks: [{ rule: 'Publishing', status: 'WARN', message: 'Draft mode' }] },
    },
  });

  it('renders platform switcher tabs and shows angle note and status', () => {
    renderSWR(<PlatformAdResults campaign={dummyCampaign} onCampaignUpdated={vi.fn()} />);

    expect(screen.getByRole('button', { name: /^instagram/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^facebook/i })).toBeInTheDocument();

    // Why this angle note
    expect(screen.getByText(/Instagram favors visual appeal/)).toBeInTheDocument();
  });

  it('switches preview when clicking another platform tab', async () => {
    renderSWR(<PlatformAdResults campaign={dummyCampaign} onCampaignUpdated={vi.fn()} />);

    expect(screen.getByTestId('instagram-preview')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: /^facebook/i }));

    expect(screen.getByTestId('facebook-preview')).toBeInTheDocument();
    expect(screen.getByText(/Facebook audience appreciates clear curriculum/)).toBeInTheDocument();
  });

  it('allows switching angle variations', async () => {
    const onCampaignUpdated = vi.fn();
    renderSWR(<PlatformAdResults campaign={dummyCampaign} onCampaignUpdated={onCampaignUpdated} />);

    expect(screen.getByText('Variant 1:')).toBeInTheDocument();
    expect(screen.getByText('Variant 2:')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: /variant 2/i }));
    expect(onCampaignUpdated).toHaveBeenCalledWith(
      expect.objectContaining({
        platform_ads: expect.objectContaining({
          instagram: expect.objectContaining({ selected_variant: 1 }),
        }),
      })
    );
  });
});

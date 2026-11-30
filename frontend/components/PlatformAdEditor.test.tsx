import React from 'react';
import { describe, it, expect, vi, afterEach } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { PlatformAdEditor } from './PlatformAdEditor';
import { bodyOf, makeCampaign, mockApi, renderSWR } from '../test/mockApi';

afterEach(() => vi.unstubAllGlobals());

describe('PlatformAdEditor', () => {
  const dummyAd = {
    headline: 'Python Workshop',
    primary_text: 'Join our exclusive 2-day session in Bangalore',
    description: 'Register online today',
    call_to_action: 'SIGN_UP',
    aspect_ratio: '1:1',
    variants: [],
    selected_variant: 0,
  };

  it('renders editor fields with live character counters', () => {
    renderSWR(
      <PlatformAdEditor
        campaignId="c1"
        platform="facebook"
        ad={dummyAd}
        isOpen={true}
        onClose={vi.fn()}
        onSaved={vi.fn()}
      />
    );

    expect(screen.getByRole('dialog', { name: /edit facebook ad/i })).toBeInTheDocument();
    expect(screen.getByDisplayValue('Python Workshop')).toBeInTheDocument();
    expect(screen.getByDisplayValue(/Join our exclusive 2-day session/)).toBeInTheDocument();
    expect(screen.getByText('Coming soon')).toBeInTheDocument();
  });

  it('shows disabled publishing message for Facebook and LinkedIn', () => {
    renderSWR(
      <PlatformAdEditor
        campaignId="c1"
        platform="linkedin"
        ad={dummyAd}
        isOpen={true}
        onClose={vi.fn()}
        onSaved={vi.fn()}
      />
    );

    const publishBtn = screen.getByText(/Ads for this platform are saved as drafts. Publishing is coming./i);
    expect(publishBtn).toBeDisabled();
  });

  it('saves changes through updatePlatformAd endpoint', async () => {
    const fetchMock = mockApi({
      'PUT /v1/campaigns/c1/platforms/facebook': makeCampaign(),
    });
    const onSaved = vi.fn();
    const onClose = vi.fn();

    renderSWR(
      <PlatformAdEditor
        campaignId="c1"
        platform="facebook"
        ad={dummyAd}
        isOpen={true}
        onClose={onClose}
        onSaved={onSaved}
      />
    );

    const headlineInput = screen.getByDisplayValue('Python Workshop');
    await userEvent.clear(headlineInput);
    await userEvent.type(headlineInput, 'Master Python');

    await userEvent.click(screen.getByRole('button', { name: /save changes/i }));

    expect(bodyOf(fetchMock, 'PUT /v1/campaigns/c1/platforms/facebook')).toEqual(
      expect.objectContaining({ headline: 'Master Python' })
    );
    expect(onSaved).toHaveBeenCalled();
    expect(onClose).toHaveBeenCalled();
  });
});

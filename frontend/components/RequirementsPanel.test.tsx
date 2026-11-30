import React from 'react';
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { RequirementsPanel, PlatformStatusChip } from './RequirementsPanel';

describe('RequirementsPanel', () => {
  it('renders status chip appropriately', () => {
    const { rerender } = render(<PlatformStatusChip status="READY" />);
    expect(screen.getByText('Ready')).toBeInTheDocument();

    rerender(<PlatformStatusChip status="NEEDS_ATTENTION" />);
    expect(screen.getByText('Needs attention')).toBeInTheDocument();

    rerender(<PlatformStatusChip status="DRAFT_ONLY" />);
    expect(screen.getByText('Draft only')).toBeInTheDocument();
  });

  it('renders checklist items with PASS, WARN, and FAIL badges', () => {
    render(
      <RequirementsPanel
        platformStatus={{
          status: 'NEEDS_ATTENTION',
          checks: [
            { rule: 'Text length', status: 'PASS', message: 'Headline within limits' },
            { rule: 'Recommendation', status: 'WARN', message: 'Primary text longer than 125 chars' },
            { rule: 'Image required', status: 'FAIL', message: 'No image uploaded' },
          ],
        }}
      />
    );

    expect(screen.getByText('Text length:')).toBeInTheDocument();
    expect(screen.getByText('Headline within limits')).toBeInTheDocument();
    expect(screen.getByText('Recommendation:')).toBeInTheDocument();
    expect(screen.getByText('Primary text longer than 125 chars')).toBeInTheDocument();
    expect(screen.getByText('Image required:')).toBeInTheDocument();
    expect(screen.getByText('No image uploaded')).toBeInTheDocument();
  });
});

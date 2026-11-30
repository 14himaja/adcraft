import React from 'react';
import { describe, it, expect, vi, afterEach } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { PlatformPicker, loadSavedPlatforms } from './PlatformPicker';
import { renderSWR } from '../test/mockApi';

afterEach(() => {
  vi.unstubAllGlobals();
  localStorage.clear();
});

describe('PlatformPicker', () => {
  it('renders selectable platform cards and requirement chips', () => {
    renderSWR(<PlatformPicker selected={['instagram']} onChange={vi.fn()} />);

    expect(screen.getByRole('checkbox', { name: /instagram/i })).toBeInTheDocument();
    expect(screen.getByRole('checkbox', { name: /facebook/i })).toBeInTheDocument();
    expect(screen.getByRole('checkbox', { name: /linkedin/i })).toBeInTheDocument();

    // Check requirement chips
    expect(screen.getAllByText('1:1').length).toBeGreaterThan(0);
    expect(screen.getAllByText('1.91:1').length).toBeGreaterThan(0);
  });

  it('shows coming soon platforms as disabled', () => {
    renderSWR(<PlatformPicker selected={['instagram']} onChange={vi.fn()} />);

    const xCard = screen.getByRole('checkbox', { name: /x \(twitter\)/i });
    expect(xCard).toBeDisabled();
    expect(screen.getAllByText('Soon').length).toBeGreaterThanOrEqual(3);
  });

  it('toggles selection and prevents unselecting all platforms', async () => {
    const onChange = vi.fn();
    renderSWR(<PlatformPicker selected={['instagram', 'facebook']} onChange={onChange} />);

    // Toggle facebook off
    await userEvent.click(screen.getByRole('checkbox', { name: /facebook/i }));
    expect(onChange).toHaveBeenCalledWith(['instagram']);
  });

  it('does not allow deselecting the only remaining platform', async () => {
    const onChangeOnlyOne = vi.fn();
    renderSWR(<PlatformPicker selected={['instagram']} onChange={onChangeOnlyOne} />);
    await userEvent.click(screen.getByRole('checkbox', { name: /instagram/i }));
    expect(onChangeOnlyOne).not.toHaveBeenCalled();
  });

  it('saves selection to localStorage', async () => {
    const onChange = vi.fn();
    renderSWR(<PlatformPicker selected={['instagram']} onChange={onChange} />);

    await userEvent.click(screen.getByRole('checkbox', { name: /facebook/i }));
    expect(onChange).toHaveBeenCalledWith(['instagram', 'facebook']);
    expect(JSON.parse(localStorage.getItem('adcraft_selected_platforms') || '[]')).toEqual([
      'instagram',
      'facebook',
    ]);
  });

  it('loads saved platforms from localStorage helper', () => {
    expect(loadSavedPlatforms(['instagram'])).toEqual(['instagram']);
    localStorage.setItem('adcraft_selected_platforms', JSON.stringify(['facebook', 'linkedin']));
    expect(loadSavedPlatforms()).toEqual(['facebook', 'linkedin']);
  });
});

import React from 'react';
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { InstagramFeedPreview } from './InstagramFeedPreview';
import { FacebookFeedPreview } from './FacebookFeedPreview';
import { LinkedInFeedPreview } from './LinkedInFeedPreview';

describe('Feed Previews', () => {
  it('renders Instagram preview with headline, caption and CTA', () => {
    render(
      <InstagramFeedPreview
        headline="Learn Python Now"
        primary_text="Join Bangalore top bootcamp"
        call_to_action="SIGN_UP"
        hashtags={['#python', '#coding']}
      />
    );

    expect(screen.getByTestId('instagram-preview')).toBeInTheDocument();
    expect(screen.getByText('Learn Python Now')).toBeInTheDocument();
    expect(screen.getByText(/Join Bangalore top bootcamp/)).toBeInTheDocument();
    expect(screen.getByText('Sign Up')).toBeInTheDocument();
    expect(screen.getByText('#python #coding')).toBeInTheDocument();
  });

  it('renders Facebook preview with headline, primary text and description', () => {
    render(
      <FacebookFeedPreview
        headline="Fast Track Your Tech Career"
        primary_text="Hands-on projects with mentors."
        description="Limited seats available."
        call_to_action="LEARN_MORE"
        website_domain="ACADEMY.DEV"
      />
    );

    expect(screen.getByTestId('facebook-preview')).toBeInTheDocument();
    expect(screen.getByText('Hands-on projects with mentors.')).toBeInTheDocument();
    expect(screen.getByText('Fast Track Your Tech Career')).toBeInTheDocument();
    expect(screen.getByText('Limited seats available.')).toBeInTheDocument();
    expect(screen.getByText('Learn More')).toBeInTheDocument();
    expect(screen.getByText('ACADEMY.DEV')).toBeInTheDocument();
  });

  it('renders LinkedIn preview with professional card and promoted tag', () => {
    render(
      <LinkedInFeedPreview
        headline="Upskill in Full-Stack Python"
        primary_text="Advance your career with industry-recognized certifications."
        call_to_action="APPLY_NOW"
        company_name="Synxa Learn"
        website_domain="synxa.ai"
      />
    );

    expect(screen.getByTestId('linkedin-preview')).toBeInTheDocument();
    expect(screen.getByText('Synxa Learn')).toBeInTheDocument();
    expect(screen.getByText('Promoted')).toBeInTheDocument();
    expect(screen.getByText('Upskill in Full-Stack Python')).toBeInTheDocument();
    expect(screen.getByText(/Advance your career/)).toBeInTheDocument();
    expect(screen.getByText('Apply Now')).toBeInTheDocument();
  });
});

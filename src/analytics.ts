import posthog from 'posthog-js';
import { setAnalyticsClient } from './track';

// Project API key is PostHog's public client token; it only allows sending events.
posthog.init('phc_DmEeEUQAtVtjACwfcqXjqzvhng6BmkVgJJ4owJtXQAQW', {
  api_host: 'https://us.i.posthog.com',
  person_profiles: 'identified_only',
  // Owner decision: no replay, and nothing a visitor types reaches PostHog.
  // Surveys, chat and tours are off in code so turning them on in the
  // PostHog dashboard can't change that.
  disable_session_recording: true,
  disable_surveys: true,
  disable_conversations: true,
  disable_product_tours: true,
  loaded: (ph) => setAnalyticsClient(ph),
});

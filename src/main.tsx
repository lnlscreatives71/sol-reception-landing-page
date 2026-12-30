import React from 'react';
import ReactDOM from 'react-dom/client';
import { Analytics } from '@vercel/analytics/react';
import { injectSpeedInsights } from '@vercel/speed-insights';
import './track';
import DemoWrapper from './components/sol/SolAgentDemo';

injectSpeedInsights();

// PostHog is a large bundle, so load it after the page has finished loading.
function loadAnalytics() {
  // A blocked load (ad blocker, offline) just means no analytics.
  const load = () => import('./analytics').catch(() => {});
  if ('requestIdleCallback' in window) requestIdleCallback(load, { timeout: 3000 });
  else setTimeout(load, 1000);
}
if (document.readyState === 'complete') loadAnalytics();
else window.addEventListener('load', loadAnalytics, { once: true });

const rootElement = document.getElementById('sol-agent-root');

if (rootElement) {
  ReactDOM.createRoot(rootElement).render(
    <React.StrictMode>
      <DemoWrapper />
      <Analytics />
    </React.StrictMode>
  );
}

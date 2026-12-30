// Named events for the sales actions. Never attach form values or anything
// a visitor typed; only what they clicked and where on the page.
//
// PostHog itself loads after the page is idle (see main.tsx), so events
// captured before then wait in the queue.

type Client = { capture: (event: string, props?: Record<string, unknown>) => void };
type Props = Record<string, unknown> | undefined;

let client: Client | null = null;
const queue: [string, Props][] = [];

function track(event: string, props?: Props): void {
  if (client) client.capture(event, props);
  else queue.push([event, props]);
}

export function setAnalyticsClient(c: Client): void {
  client = c;
  for (const [event, props] of queue.splice(0)) c.capture(event, props);
}

function section(el: Element): string | null {
  const s = el.closest('.mobile-book, section, header, footer, nav');
  return s ? s.id || s.classList[0] || s.tagName.toLowerCase() : null;
}

document.addEventListener('click', (e) => {
  const link = (e.target as Element | null)?.closest?.('a[href]');
  if (!link) return;
  const href = link.getAttribute('href') || '';
  if (href.startsWith('tel:')) {
    track('phone_number_clicked', { number: href.slice(4), section: section(link) });
  } else if (href.includes('lnlcrm.com/book')) {
    track('booking_link_clicked', { section: section(link) });
  }
});

// Fired by the contact form script in index.html after a lead is saved.
window.addEventListener('sol:lead-submitted', () => {
  track('contact_form_submitted');
});

export function trackWebCallStarted(): void {
  track('web_call_started');
}

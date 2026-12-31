// Setup-fee offer: $399 fee waived for sign-ups by Jan 31, 2027 (extended from Dec 31, 2026).
// Everything marked data-offer stays hidden after the deadline, so the page
// falls back to the normal $399 fee copy with no redeploy.
const OFFER_ENDS = Date.parse('2027-02-01T00:00:00-08:00'); // end of Jan 31, Pacific
if (Date.now() < OFFER_ENDS) {
  document.querySelectorAll('[data-offer]').forEach((el) => el.removeAttribute('hidden'));
}

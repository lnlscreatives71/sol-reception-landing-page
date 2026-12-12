// December 2026 offer: $399 setup fee waived for sign-ups by Dec 31, 2026.
// Everything marked data-offer stays hidden after the deadline, so the page
// falls back to the normal $399 fee copy with no redeploy.
const OFFER_ENDS = Date.parse('2027-01-01T00:00:00-08:00'); // end of Dec 31, Pacific
if (Date.now() < OFFER_ENDS) {
  document.querySelectorAll('[data-offer]').forEach((el) => el.removeAttribute('hidden'));
}

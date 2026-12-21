# iInvited vs web-page invitations — script draft + shot list (2026-12-08)

9:16, ~45 s, Khmer VO (Maly), no music. Built on the same pipeline as
`../iinvited/` (render.py style, captions, pink + gold).

Every claim is checked against the app code (e-invitation repo):
- RSVP choice "Anyone with the link" / "Only my guests" ("Only guests you added
  can reply, on their own link.") — `Invitation.rsvpAccess`.
- "Reset claim" (GuestsTab): the old link/QR stops working, the host sends a new one — `reset-guest-claim.ts`. Shown only for a guest who already opened their link.
- Removing a guest closes their link ("This invitation link is no longer
  active") — `Invitation.closedLinkTokens`.
- The host gets a notification on each reply — `public/rsvp.ts`.
- The host can hide a wish from the Wishes wall — `Guest.wishHidden`.
- Khmer lunar date, music, video, map, gift QR — template blocks.
We do NOT name any competitor. "Most web-page invitations" only.
Note: there is no QR door check-in feature — do not claim one.

| id | what to record (simulator, signed in as qa.consumer) | motion idea |
|----|----------|-------------|
| 00_hook | NOT the app: a plain QR code + a generic browser page mock (made in the renderer, no real brand) | QR pops in, phone camera frame |
| 01_anyone | mock web form; the name field types "Dara", then "Dara" again, "Dara" again | red ✕ stamps, list fills with duplicates |
| 02_noclose | mock link flying to many chat bubbles | red "can't close" lock-open icon |
| 03_turn | App: invitation → Guests → a guest → Share link; then open that link: the cover shows the guest's name | split: guest name on invitation glows |
| 04_onlymine | App: invitation settings → who can reply → pick "Only my guests" | zoom on the switch, green shield |
| 05_close | App: Guests → remove a guest; then the old link / QR shows "no longer active" | QR cracks, padlock closes |
| 05b_newqr | App: Guests → a guest who already opened their link → "Reset claim" → Reset; then Share shows the NEW QR; the old QR opens "no longer active" | old QR greys out with ✕, new QR slides in |
| 06_live | App: Guests list with Going / Not going counts; a reply notification drops in | count ticks up |
| 07_wishes | App: Guests → a wish → hide it | eye-off pop |
| 08_more | Guest view: date page (lunar), music button, video, map, gift QR | quick 5-cut montage, icons in a row |
| 09_cta | endcard: logo, App Store + Google Play badges | logo spring, badges slide |

## To check before VO
- 02 reworded 2026-12-08 ("តំណរបែកចេញ" was a misspelling).
- Brand said "អាយអ៊ីនវ៉ៃធីត", as in the partner ad.

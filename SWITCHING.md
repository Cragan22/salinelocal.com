# Switching which card is booking

Everything that changes with the booking card reads from one file: `js/card-status.js`. Only edit the **SETTINGS** block at the top of it.

This file isn't public: `_redirects` sends `/SWITCHING.md` to the 404 page.

## What the settings control

- The "Now booking" banner at the top of every page (its text and link)
- The nav: where **Advertise** goes, which card shows in its dropdown and in the mobile menu, and the **Booking** badges
- Each card page's state sections (both versions are in the HTML; the script shows one):
  - **Spotlight page:** hero tag and button, spot layout and counter, Claim Your Spot form, the "Spotlight is sold out" section, the compare note (shown only while both cards are booking)
  - **Community Card page:** "Sold out" hero tag and hero button, the spot layout with SOLD markers, the bridge to the Spotlight with the notify-me form, the Claim Your Spot form, the compare note (shown only while both cards are booking)
- The Spotlight's sold spots

The HTML defaults to the current state (Spotlight booking, Community Card between editions), so the pages are right even if the script doesn't load. If you change the defaults for a long stretch, the pages still work. They just flash the old state for a split second before the script runs.

## Start a new Spotlight edition

In `js/card-status.js`, under `"spotlight"`:

1. Set `edition` (named for the month it lands in homes, like `"March 2027"`), `reserveBy` (like `"March 19, 2027"`) and `mailWindow` (like `"late March 2027"`).
2. Empty `soldSpots` and `dividedSpots` (leave the `{ }`).
3. Leave `status: "booking"` and `nowBooking: "spotlight"`.

Then update this page text by hand in `spotlight.html` (the FAQ is plain text and doesn't read the settings):

- FAQ "When does the next card mail?": change the edition, mail window and close date. Change it in the visible FAQ **and** the FAQPage JSON-LD in the `<head>`, word for word.
- The static fallback text inside the `data-sl-text` spans and the banner in every page will still show the old dates if the script fails. Optional, but you can find-and-replace them across all `.html` files.

Add the finished card to `past-cards.html` (newest first).

## Mark a Spotlight spot sold

In `soldSpots`, add one line per spot: the spot's ID and the category.

```js
soldSpots: {
  "front-l1": "Roofing",
  "back-s3": "Dental"
},
```

Spot IDs on the side without the Directory:

| Position | ID |
|---|---|
| Top left, upper / lower Small | `front-s1` / `front-s2` |
| Top middle Medium | `front-m1` |
| Top right, upper / lower Small | `front-s3` / `front-s4` |
| Bottom left Large | `front-l1` |
| Bottom right, upper / lower Small | `front-s5` / `front-s6` |

The other side has the Directory at the top left, in place of three Smalls:

| Position | ID |
|---|---|
| Below the Directory, middle Small | `back-s1` |
| Top right Medium | `back-m1` |
| Bottom left Large | `back-l1` |
| Bottom right, upper / lower Small | `back-s5` / `back-s6` |

The Directory is plain HTML in `spotlight.html` (search for `sp-dir`). It's drawn twice: in the Live View and in the Directory section. The Directory section's price, issue month, deadline and Stripe link are also plain text there, so update them for each edition.

Use the category, never the business name. The counter above the layout updates itself.

## Divide a bigger spot into smaller ones (internal only)

Never mention this on the site. In `dividedSpots`, add the spot and what to divide it into:

```js
dividedSpots: {
  "front-l1": "medium",  // Large -> two Mediums: front-l1-m1 (left), front-l1-m2 (right)
  "back-l1": "small",    // Large -> four Smalls: back-l1-s1, -s2 (top row), -s3, -s4 (bottom row)
  "front-m1": "small"    // Medium -> two Smalls: front-m1-s1 (top), front-m1-s2 (bottom)
},
```

The layout draws the smaller spots inside that area with the same gutters, labeled with their own size and price. Mark them sold by their new IDs, like `"front-l1-m2": "Plumbing"`. Remove the line to put the spot back to one piece.

## Put the Community Card back on sale

### 1. Settings (`js/card-status.js`)

```js
nowBooking: "community-card",
```

Under `"community-card"`: set `status: "booking"` and fill in `edition`, `reserveBy` and `mailWindow`. Check `reach`.

Under `"spotlight"`: set `status: "between-editions"` (or leave it `"booking"` if both cards are on sale at once).

### 2. Community Card page text (`community-card.html`)

- **Spot layout:** reset the SPOT MAP spots for the new card. Each spot is a line like `<div class="cc-spot" data-status="sold" data-category="Florist">`. For an open spot, use the line the page used before it sold out: `<div class="cc-spot is-open" data-status="open">OPEN<small>$250</small><small class="cc-spot-size">2.75" wide x 2.5" high</small></div>`. Also update the availability eyebrow ("Sold Out · Targeting Nov–Dec 2026"), heading and paragraph above it.
- **FAQ** (visible FAQ **and** the FAQPage JSON-LD, word for word):
  - Change "When is the next Community Card?" back to **"When does the card mail?"** with the answer: "The card mails as soon as all 16 spots are sold. I won't promise a date until the last spot is filled, and I'll let you know as soon as it's headed to the post office." (Or write a new answer with the real mail date.)
  - In "What if my category is already taken?", add back the last sentence: "Taken categories are marked on the card layout above."
- Review the hero copy and the value-prop paragraph so they fit the new card.

### 3. If both cards are on sale at once

Add this question back to the end of the Spotlight FAQ (`spotlight.html`, visible FAQ and JSON-LD):

- **Is there a smaller option?** "Yes. The Saline Local Community Card is a 6.5 by 12 inch card that goes to roughly 5,000 homes in Benton. Every spot is $250. See the Community Card" (the last words link to `/community-card`; in the JSON-LD it's `<a href=\"https://salinelocal.com/community-card\">See the Community Card<\/a>`).

The compare notes on both pages come back on their own while both cards are booking.

### 4. When the Spotlight is between editions

The Spotlight page hides its spot layout and claim form and shows a "The Spotlight is sold out. The Community Card is booking now." section instead. Read that section's copy before you deploy, and update the Spotlight FAQ "When does the next card mail?" by hand.

## Forms

Both Netlify form names stay the same no matter which card is booking:

- `spotlight-claim` (Spotlight Claim Your Spot)
- `community-card-claim` (Community Card Claim Your Spot)
- `community-card-waitlist` (Community Card notify-me, email only)

All three are always in the page HTML, so Netlify keeps detecting them even while one is hidden.

## After any change

Push to `main` to deploy (15 Netlify credits). Bundle settings changes with other edits when you can.

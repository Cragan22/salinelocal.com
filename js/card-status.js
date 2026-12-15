/* ════════════════════════════════════════════════════════════════
   CARD STATUS SETTINGS
   Which card is booking, and what each page says about it.
   See SWITCHING.md for step-by-step instructions.
   Only edit the SETTINGS block. Everything below it reads from it.
════════════════════════════════════════════════════════════════ */
var SL_CARD_SETTINGS = {

  // The card the site-wide banner and the nav "Booking" badge promote.
  // "spotlight" or "community-card"
  nowBooking: "spotlight",

  cards: {

    "spotlight": {
      name: "Saline Local Spotlight",
      shortName: "Spotlight",
      page: "/spotlight",
      // "booking" or "between-editions"
      status: "booking",
      // Cards are named for the month they land in homes.
      edition: "February 2027",
      reserveBy: "January 22, 2027",
      mailWindow: "early February 2027",
      reach: "10,000+ homes across Saline County",

      // Sold spots on the 9x12 layout. Add one line per sold spot:
      //   "front-l1": "Roofing",
      // Spot IDs, one side: front-s1 to front-s6, front-m1, front-l1.
      // Other side (has the Directory): back-s1, back-s5, back-s6, back-m1, back-l1.
      // Category only, never a business name.
      soldSpots: {
        "back-s5": "Home Decor",
        "back-s6": "Electrician"
      },

      // Divided spots (internal only, see SWITCHING.md). Examples:
      //   "front-l1": "medium",  // Large -> front-l1-m1, front-l1-m2
      //   "back-l1": "small",    // Large -> back-l1-s1 to back-l1-s4
      //   "front-m1": "small",   // Medium -> front-m1-s1, front-m1-s2
      dividedSpots: {
      }
    },

    "community-card": {
      name: "Saline Local Community Card",
      shortName: "Community Card",
      page: "/community-card",
      status: "between-editions",
      // Fill these in before putting the Community Card back on sale.
      edition: "",
      reserveBy: "",
      mailWindow: "",
      reach: "about 5,000 homes in Benton"
    }

  }
};
/* ═════════════════════ END OF SETTINGS ═════════════════════ */


(function () {
  var S = SL_CARD_SETTINGS;

  // ── Spot sizes (inches) and prices for the Spotlight layout ─────
  var SIZES = {
    s: { name: "Small",  price: "$300", dims: "2.75\" × 2.4375\"" },
    m: { name: "Medium", price: "$550", dims: "2.75\" × 5\"" },
    l: { name: "Large",  price: "$900", dims: "5.625\" × 5\"" }
  };

  function card(key) { return S.cards[key] || {}; }

  // Derived text fields, usable in HTML as data-sl-text="spotlight.reserveByShort"
  function field(path) {
    var parts = path.split(".");
    var c = card(parts[0]);
    var f = parts[1];
    var noYear = function (v) { return (v || "").replace(/,?\s*\d{4}$/, ""); };
    if (f === "reserveByShort") return noYear(c.reserveBy);
    if (f === "mailWindowShort") return noYear(c.mailWindow);
    if (f === "editionMonth") return (c.edition || "").split(" ")[0];
    return c[f] == null ? "" : String(c[f]);
  }

  function bannerText(c) {
    return "the " + c.edition + " " + c.shortName + ". " +
      c.reach.charAt(0).toUpperCase() + c.reach.slice(1) +
      ". Reserve your spot by " + field(S.nowBooking + ".reserveByShort").replace(" ", "\u00a0") + ".";
  }

  function apply() {
    var booking = card(S.nowBooking);

    // Site-wide banner
    document.querySelectorAll("[data-sl-banner]").forEach(function (el) {
      el.setAttribute("href", booking.page + "#claim-your-spot");
      var t = el.querySelector("[data-sl-banner-text]");
      if (t) t.textContent = bannerText(booking);
      el.hidden = booking.status !== "booking";
    });

    // Nav: Advertise goes to the booking card; closed cards drop out of the menu
    document.querySelectorAll("[data-sl-nav-advertise]").forEach(function (el) {
      el.setAttribute("href", booking.page + ".html");
    });
    document.querySelectorAll("[data-sl-nav-card]").forEach(function (el) {
      var key = el.getAttribute("data-sl-nav-card");
      el.hidden = card(key).status !== "booking" && key !== S.nowBooking;
    });
    document.querySelectorAll("[data-sl-booking-badge]").forEach(function (el) {
      var key = el.getAttribute("data-sl-booking-badge") || S.nowBooking;
      el.hidden = card(key).status !== "booking";
    });

    // State sections: data-sl-show="community-card:between-editions"
    // Several conditions separated by spaces must all match.
    document.querySelectorAll("[data-sl-show]").forEach(function (el) {
      var rules = el.getAttribute("data-sl-show").trim().split(/\s+/);
      el.hidden = !rules.every(function (r) {
        var rule = r.split(":");
        return card(rule[0]).status === rule[1];
      });
    });

    // Text fields: data-sl-text="spotlight.edition"
    document.querySelectorAll("[data-sl-text]").forEach(function (el) {
      el.textContent = field(el.getAttribute("data-sl-text"));
    });

    renderSpotlightLayout();

    // The banner sits above the sticky header, so open the mobile menu
    // right under wherever the header is.
    var toggle = document.getElementById("nav-toggle");
    var mobileNav = document.getElementById("mobile-nav");
    var header = document.querySelector(".site-header");
    if (toggle && mobileNav && header) {
      toggle.addEventListener("click", function () {
        mobileNav.style.top = Math.max(0, header.getBoundingClientRect().bottom) + "px";
      });
    }
  }

  // ── Spotlight 9x12 spot layout ─────────────────────────────────
  // openLabel: lead with "Open" (the Directory illustration) instead of the size
  function spotHTML(id, size, openLabel) {
    var sold = (card("spotlight").soldSpots || {})[id];
    var s = SIZES[size];
    var el = document.createElement("div");
    el.className = "cc-spot sp-spot sp-" + size + (sold ? " is-sold" : " is-open");
    el.setAttribute("data-spot", id);
    if (sold) {
      el.innerHTML = "<strong>SOLD</strong><small></small>";
      el.querySelector("small").textContent = sold;
    } else if (openLabel) {
      el.innerHTML = "<strong>Open</strong><small>" + s.name + " " + s.price + "</small>";
    } else {
      el.innerHTML = "<strong>" + s.name + "</strong><small>" + s.price +
        "</small><span class=\"sp-dims\">" + s.dims + "</span>";
    }
    return el;
  }

  function renderSpotlightLayout() {
    var faces = document.querySelectorAll("[data-sp-face]");
    if (!faces.length) return;
    var divided = card("spotlight").dividedSpots || {};
    var open = 0, sold = 0;

    faces.forEach(function (face) {
      // The Directory illustration repeats the same card, so it isn't counted.
      var repeat = !!face.closest("[data-sp-repeat]");
      face.querySelectorAll("[data-sp-slot]").forEach(function (slot) {
        var id = slot.getAttribute("data-sp-slot");
        var size = slot.getAttribute("data-sp-size");
        var into = divided[id];
        slot.innerHTML = "";
        slot.className = "sp-slot sp-slot-" + size;
        var parts = [];
        if (size === "l" && into === "medium") {
          slot.classList.add("sp-div-mm");
          parts = [[id + "-m1", "m"], [id + "-m2", "m"]];
        } else if (size === "l" && into === "small") {
          slot.classList.add("sp-div-ssss");
          parts = [[id + "-s1", "s"], [id + "-s2", "s"], [id + "-s3", "s"], [id + "-s4", "s"]];
        } else if (size === "m" && into === "small") {
          slot.classList.add("sp-div-ss");
          parts = [[id + "-s1", "s"], [id + "-s2", "s"]];
        } else {
          parts = [[id, size]];
        }
        parts.forEach(function (p) {
          var el = spotHTML(p[0], p[1], repeat);
          if (repeat) { /* already counted */ }
          else if (el.classList.contains("is-sold")) sold++; else open++;
          slot.appendChild(el);
        });
      });
    });

    var a = document.getElementById("spAvailableCount");
    var b = document.getElementById("spSoldCount");
    if (a) a.textContent = open;
    if (b) b.textContent = sold;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", apply);
  } else {
    apply();
  }
})();

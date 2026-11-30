/* The Store's product list. Edit this file to add products or switch them on.

   status:  "prototype"   boards exist, not for sale yet ("Get notified")
            "available"   for sale: shows the buy buttons below
            "development" being designed: "Get updates" button
            "planned"     on the roadmap, no buttons
   price:   text shown on the card, e.g. "CAD 59". Leave "" to hide.
   stripe:  a Stripe Payment Link (dashboard.stripe.com > Payment Links), e.g. "https://buy.stripe.com/..."
   paypal:  a PayPal payment link from your PayPal Business account
   image:   a file in site/img/, or "" for the placeholder
   points:  feature list (ticks); specs: [label, value] rows; note: small print under them
   link:    the card's "Details" button
*/
window.PRODUCTS = [
  {
    id: "diy-kit",
    name: "open-dvr DIY kit",
    version: "v0.2",
    status: "prototype",
    price: "",
    stripe: "",
    paypal: "",
    image: "kit.png",
    summary: "Our decoder board turns a Luckfox Pico Pro or Max into an analog DVR. It taps your camera line in parallel, so it never touches your live feed.",
    points: [
      "Techpoint TP9950 video decoder: every field, PAL and NTSC",
      "Plugs into the Luckfox camera connector with its 20-pin ribbon cable",
      "On-board MEMS microphone, wired to the Luckfox's audio input",
      "One 5 V feed from your flight controller powers both boards",
      "SH1.0 plug for the usual 3-wire DVR harness, or a row of labelled solder pads",
      "Reverse-polarity and ESD protection, and a fuse on the camera power out",
      "Solder jumper for 75 ohm termination when you bench-test a camera straight in",
      "Tested on a camera before it ships",
    ],
    specs: [
      ["PAL", "960 x 576 at 50 fps*"],
      ["NTSC", "960 x 480 at 59.94 fps*"],
      ["Audio", "On-board MEMS microphone, in sync with the video"],
      ["Storage", "microSD in the Luckfox, up to 512 GB*"],
      ["Board", "28 x 38 mm"],
      ["You add", "A Luckfox Pico Pro or Max and a microSD card"],
    ],
    note: "* What our 0.9 recorder does today. Final numbers once the kit is tested.",
    link: "dvr.html#next",
  },
  {
    id: "aio",
    name: "open-dvr 20 x 20",
    version: "",
    status: "development",
    price: "",
    stripe: "",
    paypal: "",
    image: "dvr-board.png",
    summary: "Recorder, video decoder, gyro and microphone on one board that sits in your stack. Gyro logs for Gyroflow, WiFi offload planned.",
    points: [],
    specs: [],
    note: "",
    link: "products.html",
  },
];

/* "Get notified" opens the sign-up form on the Products page. */
window.NOTIFY_URL = "products.html#notify";

/* The sign-up form. Fill in `action` once your newsletter account exists; until then the form
   shows "Sign-up opens soon" and sends nothing.
     action: the service's form address. Buttondown: "https://buttondown.com/api/emails/embed-subscribe/YOUR-USERNAME"
     field:  the name the service expects for the email box ("email" for Buttondown)
     extra:  hidden fields sent with it (Buttondown files the sign-up under this tag) */
window.NOTIFY = { action: "", field: "email", extra: { tag: "updates" } };

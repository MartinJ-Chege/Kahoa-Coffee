import json, html, re, os
D = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(D)
SITE = 'https://kahoa.shop'
CSS = open(os.path.join(D, 'style.css')).read()
CSS += ('figure{margin:26px 0}figure img{width:100%;height:auto;display:block;border-radius:10px}figcaption{font-size:13px;color:var(--text-l);margin-top:8px;font-style:italic}'
        '.btnrow{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-top:8px}.btn-line{display:inline-block;border:1px solid var(--gold);color:var(--gold);padding:14px 30px;font-size:12px;font-weight:600;letter-spacing:2px;text-transform:uppercase;text-decoration:none}'
        '.hero .btnrow{margin-top:26px}main ul li{margin-bottom:6px}main a{color:var(--mid)}.note{font-size:14px;color:var(--text-l)}')
NAV = open(os.path.join(D, 'nav.html')).read()
FOOT = open(os.path.join(D, 'foot.html')).read()
GA = ('<script src="https://www.googletagmanager.com/gtag/js?id=G-MP3BK1KXZ7" async></script>\n'
      "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-MP3BK1KXZ7');</script>\n")
FONTS = ('<link href=https://fonts.googleapis.com rel=preconnect><link crossorigin href=https://fonts.gstatic.com rel=preconnect>\n'
         '<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,400&family=Montserrat:wght@300;400;600&display=swap" media=print onload="this.media=\'all\'"><noscript><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,400&family=Montserrat:wght@300;400;600&display=swap"></noscript>\n')

PKG_TABLE = ('<table><tr><th>Package</th><th>Price</th><th>What you get</th></tr>'
  '<tr><td><strong>Coffee Break</strong></td><td>$500</td><td>1 hour, up to about 30 guests, 1 barista. Drip coffee, hot cocoa and Kenyan tea with whole milk, oat milk and our house syrups.</td></tr>'
  '<tr><td><strong>Essentials</strong></td><td>$750</td><td>2 hours, about 50 guests, 1 barista. Espresso bar plus Kifaru Spice Cold Brew on tap, 1 signature drink.</td></tr>'
  '<tr><td><strong>Premium</strong></td><td>$1,100</td><td>3 hours, about 100 guests, 2 baristas. Full espresso bar, Kifaru Spice Cold Brew or Nitro on tap, 2 signature drinks, custom menu cards.</td></tr>'
  '<tr><td><strong>Full Experience</strong></td><td>$1,850</td><td>4+ hours, 150+ guests, 2 to 3 baristas. Cold brew or nitro on tap, co-branded cart and signage, latte art printer, 3 signature drinks.</td></tr></table>'
  '<p class=note>Prices are before 8.25% Texas sales tax. Travel is included within 30 miles of downtown Austin; farther venues add $1.50 per mile round trip. A 30% deposit holds your date (50% for Coffee Break), or pay in full and save 5% on service.</p>')

def page(slug, title, desc, kw, eyebrow, h1, lede, answer, body, faqs, related, cta, service, img, btns):
    url = f'{SITE}/{slug}.html'
    ld = [
      {"@context": "https://schema.org", "@type": "Service", "name": service['name'], "serviceType": service['type'], "description": desc,
       "provider": {"@type": "LocalBusiness", "name": "Kahoa Coffee", "url": SITE, "image": SITE + "/kahoalogo.png", "email": "info@kahoa.shop",
                    "address": {"@type": "PostalAddress", "addressLocality": "Austin", "addressRegion": "TX", "addressCountry": "US"}},
       "areaServed": [{"@type": "City", "name": c} for c in service.get("area", ["Austin", "Round Rock", "Manor", "Pflugerville", "Cedar Park", "Georgetown", "Dripping Springs"])],
       "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": service['low'], **({"highPrice": service['high']} if service.get('high') else {})},
       "url": url},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in faqs]},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": h1_plain(h1), "item": url}]}]
    e = html.escape
    out = ('<!doctype html><html lang=en><head><meta charset=UTF-8>\n' + GA +
      '<meta content="width=device-width,initial-scale=1.0" name=viewport>\n'
      f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n<meta name="keywords" content="{e(kw)}">\n'
      f'<meta content=index,follow name=robots>\n<link href={url} rel=canonical>\n'
      f'<meta property="og:type" content="website"><meta property="og:site_name" content="Kahoa Coffee"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/{img[0]}">\n'
      f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITE}/{img[0]}">\n'
      '<link rel=icon type=image/png href=/kahoalogo.png><link rel=apple-touch-icon href=/kahoalogo.png>\n' + FONTS +
      f'<style>{CSS}</style>\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head><body>\n' + NAV + '\n'
      f'<header class=hero><p class=eyebrow>{eyebrow}</p><h1>{h1}</h1><p class=lede>{lede}</p><div class=btnrow>{btns}</div></header>\n'
      f'<main><div class=answer><p><strong>The short answer:</strong> {answer}</p></div>\n{body}\n'
      '<h2>Frequently asked questions</h2><div class=faq>' + ''.join(f'<details><summary>{e(q)}</summary><p>{a}</p></details>' for q, a in faqs) + '</div></main>\n'
      f'<section class=cta-band><h2>{cta[0]}</h2><p>{cta[1]}</p><div class=btnrow>{cta[2] if len(cta)>2 else BOOKB}</div></section>\n'
      '<div class=related><h2>Keep reading</h2>' + ''.join(f'<a href="{h}">{t} &rarr;</a>' for h, t in related) + '</div>\n' + FOOT +
      '\n<script src="/kahoa-track.js?v=1" defer></script>\n<script src=\"/kahoa-nav.js?v=1\" defer></script>\n</body></html>\n')
    open(os.path.join(REPO, slug + '.html'), 'w').write(out)
    return url

def h1_plain(h):
    return re.sub('<[^>]+>', '', h)

def fig(src, w, h, alt, cap, crop=None):
    st = f' style="aspect-ratio:{crop};object-fit:cover"' if crop else ''
    return f'<figure><img src="/{src}" alt="{html.escape(alt)}" width={w} height={h} loading=lazy{st}><figcaption>{cap}</figcaption></figure>'

BOOKB = '<a class=btn-gold href=/vip-cart.html>Book now</a><a class=btn-line href="/coffee-cart.html#cc-inquire">Get a free quote</a>'
BOOK = '<a class=btn-gold href=/vip-cart.html>Check your date</a><a class=btn-line href="/coffee-cart.html#cc-inquire">Get a free quote</a>'
urls = []
EV_BTNS = '<a class=btn-gold href="/events.html#ev-inquire">Request a quote</a><a class=btn-line href=/events.html>See brand packages</a>'
EV_PKGS = ('<p><strong>Three packages:</strong> the Hosted Coffee Bar from $3,500 (about 4 hours, 3 baristas, no guest cap, about 200 cups an hour), the Signature Brand Activation (about 6 hours, a second espresso station for about 300 cups an hour, fully custom-printed cups, 2 signature drinks, a branded bar front) and the Flagship Festival Takeover (8-hour days, two espresso stations, 4 baristas, 2-day minimum). Signature and Flagship are quoted on their own, based on guests, hours, menu and date. Prices are before 8.25% sales tax. SXSW, ACL and Formula 1 weekends, and bookings made less than 14 days out, add 15%. Travel is free within 30 miles of Austin, then $1.50 a mile.</p>'
           '<p>See every option on our <a href=/events.html>brand events page</a>, or request a quote and we\'ll reply within one business day.</p>')
EV_WHAT = ('<h2>What we bring</h2><ul>'
           '<li><strong>Baristas and a full bar.</strong> Espresso drinks, Kifaru Spice Cold Brew and Kifaru Spice Nitro on tap.</li>'
           '<li><strong>Your brand everywhere.</strong> Custom printed cups, menu cards, signage and a branded signature drink.</li>'
           '<li><strong>A shareable moment.</strong> Our latte art printer puts your logo or campaign art on the foam of every latte.</li>'
           '<li><strong>A recap afterward.</strong> Cups served, the peak hour and photos from the day, for your team\'s report.</li></ul>')
def disclaim(names):
    return f'<p class=note>{names} are trademarks of their respective owners. Kahoa Coffee is not affiliated with or endorsed by them. We serve private brand and corporate events held around these weeks.</p>'

# 1. Corporate / office
urls.append(page('corporate-coffee-catering-austin',
 'Corporate Coffee Catering Austin | Office Coffee Bar from $500 | Kahoa',
 'Coffee catering for Austin offices, meetings, client events and trade shows. A barista-run espresso bar and Kenyan cold brew, from $500. Quotes and invoices for your team.',
 'corporate coffee catering Austin, office coffee catering Austin, office coffee pop-up Austin, coffee bar for corporate events Austin, trade show coffee catering Austin, employee appreciation coffee Austin',
 'Corporate &amp; Office Coffee', 'Corporate coffee catering in <em>Austin</em>',
 'A barista-run espresso bar for your office, client event or trade show booth, serving single-origin Kenyan coffee.',
 'Kahoa brings a full coffee bar to Austin offices and corporate events: baristas, espresso drinks, Kifaru Spice Cold Brew on tap, setup and cleanup. Packages start at $500, and we send a quote and invoice your team can approve before anyone pays.',
 ''.join([
 '<h2>Coffee your team will actually line up for</h2>',
 '<p>Office coffee is usually an afterthought. A real barista making lattes, a cold brew tap and a menu with a story behind it turns a regular Tuesday into something people talk about. Our coffee is single-origin Kenyan, from our family\'s farm and farmers around that region, roasted in Texas, so it tastes different from what your team drinks every day.</p>',
 '<h3>Where companies use us</h3><ul>',
 '<li><strong>Office pop-ups and all-hands meetings.</strong> A morning coffee bar for the whole floor.</li>',
 '<li><strong>Employee and client appreciation.</strong> A thank-you people remember, without a long planning cycle.</li>',
 '<li><strong>Trade shows and conferences.</strong> A coffee line pulls people to your booth and keeps them there long enough to talk.</li>',
 '<li><strong>Launches, open houses and holiday parties.</strong> Add your logo to sleeves, cups or the foam itself.</li></ul>',
 fig('kahoa-office-cart-barista.webp', 1400, 1867, 'A Kahoa barista making drinks at the Kahoa coffee cart during a corporate event in a downtown Austin high-rise', 'Our coffee cart at a corporate event in downtown Austin.', '1400/1500'),
 '<figure><video src="/kahoa-office-cart-views.mp4" poster="/kahoa-office-cart-views-poster.jpg" width=540 height=960 autoplay muted loop playsinline preload=none style="display:block;width:100%;max-width:340px;height:auto;margin:0 auto;border-radius:10px" aria-label="Short video of a Kahoa barista grinding and brewing coffee at an office event"></video><figcaption style="text-align:center">Coffee with a view, at an office event in Austin.</figcaption></figure>',
 '<h2>Packages and prices</h2>', PKG_TABLE,
 '<h2>Put your brand on every cup</h2>',
 '<p>For company events we can put your logo or message almost anywhere: custom logo sleeves ($150 for up to 250 guests), logo stickers on cups, fully printed cups, and our latte art printer, which prints your logo onto the milk foam of each latte in seconds. The printer is $175, or included with Full Experience.</p>',
 '<h2>Easy for your procurement team</h2>',
 '<p>Not every company can pay with a card on a website. Ask for a free quote and we send a written quote with a link to sign and pay, or pay by bank transfer or Zelle. We can send a W-9 for your records. For brand activations and larger corporate events with hundreds of guests, see our <a href=/events.html>brand events page</a>, where Hosted Coffee Bars start at $3,500.</p>',
 ]),
 [('How much does corporate coffee catering cost in Austin?', 'Kahoa\'s coffee cart packages start at $500 for a 1-hour hot coffee bar for about 30 guests. An espresso bar with cold brew starts at $750 for 2 hours. Prices are before 8.25% sales tax, and travel within 30 miles of downtown Austin is included.'),
  ('Can you invoice our company instead of taking a card online?', 'Yes. Request a free quote and we send a written quote you can sign and pay online, or pay by bank transfer or Zelle. We can also provide a W-9.'),
  ('Can you put our logo on the cups?', 'Yes. We offer custom logo sleeves, logo stickers, fully printed cups and a latte art printer that prints your logo onto the foam of each latte.'),
  ('Do you serve trade shows and conferences?', 'Yes. A coffee bar at your booth draws people in. For large conferences or multi-day shows, our <a href=/events.html>brand events</a> packages are built for hundreds of cups an hour.'),
  ('How far ahead should we book?', 'Online booking is open for dates at least 48 hours away, but for office events we suggest 2 to 3 weeks, and longer if you want custom cups or sleeves.')],
 [('/coffee-cart.html', 'All coffee cart packages and the full drink menu'), ('/events.html', 'Brand activations and Hosted Coffee Bars'), ('/nitro-cold-brew-catering-austin.html', 'Nitro cold brew catering in Austin')],
 ('Bring the coffee bar to your office', 'Pick a package and book online in minutes, or ask for a quote your team can approve.'),
 {'name': 'Corporate coffee catering in Austin', 'type': 'Corporate coffee catering', 'low': '500', 'high': '1850'},
 ('kahoa-office-cart-barista.webp',), BOOK))

# 2. Wedding
urls.append(page('wedding-coffee-cart-austin',
 'Wedding Coffee Cart Austin | Espresso Bar for Weddings from $500 | Kahoa',
 'A Kenyan coffee cart for your Austin or Hill Country wedding: espresso bar, signature drinks named for you, and a latte art printer that puts your photo on the foam.',
 'wedding coffee cart Austin, wedding espresso bar Austin, coffee bar for wedding Texas Hill Country, mobile coffee cart wedding Austin, latte art printer wedding',
 'Weddings', 'A wedding coffee cart in <em>Austin</em>',
 'An espresso bar, signature drinks made for the two of you, and coffee with a story your guests will ask about.',
 'Kahoa brings a full coffee cart to weddings in Austin and the Texas Hill Country: baristas, espresso drinks, Kifaru Spice Cold Brew and Nitro, and add-ons like custom sleeves and a latte art printer. Packages start at $500, and travel within 30 miles of downtown Austin is included.',
 ''.join([
 '<h2>Why couples add a coffee bar</h2>',
 '<p>A coffee cart gives guests something to gather around during cocktail hour, a warm drink when the evening cools down, and a pick-me-up before the dancing starts. It\'s also one of the few things at a wedding that every guest, from your grandmother to your college friends, actually uses.</p>',
 fig('kahoa-cart-event-sunset.webp', 1600, 679, 'A Kahoa barista serving an iced latte at the Kahoa coffee cart during an outdoor evening event', 'The Kahoa coffee cart, set up for an evening event.'),
 '<h2>Make it personal</h2><ul>',
 '<li><strong>Signature drinks named for you.</strong> Pick from our menu, or have us create a drink just for the two of you, with its own sign.</li>',
 '<li><strong>Your photo on the foam.</strong> Our latte art printer prints your photo, monogram or wedding date onto each latte in seconds. Guests take pictures before they take a sip.</li>',
 '<li><strong>Sleeves with your names.</strong> Custom sleeves printed with your names or monogram, on every hot drink.</li>',
 '<li><strong>Espresso and pour-over.</strong> Choose an espresso bar for the crowd, a hand-poured Pour-Over Reserve for a slower, special moment, or both. Both is our favorite for weddings.</li></ul>',
 '<h2>Packages and prices</h2>', PKG_TABLE,
 '<p>For weddings of 75 to 150 guests, Premium or Full Experience is usually the right fit. You can see the full signature drink menu on our <a href=/coffee-cart.html#signature-drinks>coffee cart page</a>.</p>',
 '<h2>Booking your date</h2>',
 '<p>Wedding dates go first, especially in spring and fall. You can check your date and book online right away, or ask for a free quote if you\'re still comparing. Custom sleeves need about 3 weeks and printed cups about 4, so book early if you want them.</p>',
 ]),
 [('How much does a coffee cart cost for a wedding in Austin?', 'Kahoa\'s packages start at $500. For most weddings, Premium ($1,100, 3 hours, about 100 guests, 2 baristas) or Full Experience ($1,850, 4+ hours, 150+ guests) is the right fit. Prices are before 8.25% sales tax.'),
  ('Do you travel to Hill Country wedding venues?', 'Yes. Travel within 30 miles of downtown Austin is included. Venues farther out add $1.50 per mile for the round trip.'),
  ('Can you print our photo on the lattes?', 'Yes. Our latte art printer prints a photo, monogram or message onto the foam in edible ink. It\'s $175, or included with Full Experience.'),
  ('Can you make a signature drink for our wedding?', 'Yes. Pick drinks from our signature menu, or add a custom drink created just for you, with its own sign on the menu.'),
  ('How do we hold our date?', 'A 30% deposit holds your date, or pay in full and save 5% on service. You can book online or request a free quote first.')],
 [('/coffee-cart.html', 'All coffee cart packages and the full drink menu'), ('/blog/kahoa-coffee-cart-events.html', 'Making your events special, one cup at a time'), ('/nitro-cold-brew-catering-austin.html', 'Nitro cold brew for your celebration')],
 ('Let\'s make your wedding a little sweeter', 'Check your date and book online, or ask for a free quote while you plan.'),
 {'name': 'Wedding coffee cart in Austin', 'type': 'Wedding coffee catering', 'low': '500', 'high': '1850'},
 ('kahoa-cart-event-sunset.webp',), BOOK))

# 3. SXSW 2027
urls.append(page('sxsw-coffee-catering',
 'SXSW 2027 Coffee Catering & Branded Coffee Bars | Kahoa Coffee Austin',
 'Branded coffee bars for SXSW 2027 (March 15 to 21) activations, lounges and parties in Austin. Kenyan cold brew, nitro and custom cups. Hosted Coffee Bars from $3,500.',
 'SXSW 2027 coffee catering, SXSW coffee bar, SXSW activation coffee, branded coffee bar Austin, experiential marketing coffee Austin, SXSW brand activation catering',
 'SXSW 2027 &middot; March 15&ndash;21', 'Coffee for your <em>SXSW 2027</em> activation',
 'A branded coffee bar that pulls people into your space and keeps them there long enough to talk.',
 'Kahoa runs branded coffee bars for SXSW activations, lounges and brand houses in Austin: espresso, Kifaru Spice Cold Brew and Nitro on tap, custom cups and your logo on the foam. Packages start at $3,500 for the Hosted Coffee Bar: about 4 hours, 3 baristas and no guest cap. SXSW 2027 runs March 15 to 21, and peak-week dates are limited.',
 ''.join([
 '<h2>Why coffee works at SXSW</h2>',
 '<p>SXSW days are long, and everyone is looking for two things: a good coffee and a reason to stop walking. A branded coffee bar gives people both. It brings foot traffic into your activation, gives your team time to talk to guests, and puts your logo in hundreds of hands walking around downtown.</p>',
 fig('kahoa-festival-booth-line.webp', 1400, 1867, 'A long line of guests at the Kahoa Coffee booth at an Austin coffee festival', 'A coffee line at the Austin Coffee Festival, where we served around 2,000 cups over two days.', '1400/1150'),
 '<h2>What we bring</h2><ul>',
 '<li><strong>Baristas and a full bar.</strong> Espresso drinks, Kifaru Spice Cold Brew and Kifaru Spice Nitro on tap.</li>',
 '<li><strong>Your brand everywhere.</strong> Custom printed cups, menu cards, signage and a branded signature drink.</li>',
 '<li><strong>A shareable moment.</strong> Our latte art printer puts your logo or campaign art on the foam of every latte.</li>',
 '<li><strong>A recap afterward.</strong> Cups served and photos from the day, for your team\'s report.</li></ul>',
 '<h2>Packages</h2>',
 '<p><strong>Three packages:</strong> the Hosted Coffee Bar from $3,500 (about 4 hours, 3 baristas, no guest cap, about 200 cups an hour), the Signature Brand Activation (about 6 hours, a second espresso station for about 300 cups an hour, fully custom-printed cups, 2 signature drinks, a branded bar front) and the Flagship Festival Takeover (8-hour days, two espresso stations, 4 baristas, 2-day minimum). Signature and Flagship are quoted on their own, based on guests, hours, menu and date. SXSW, ACL and Formula 1 weekends carry a 15% peak-week premium, and bookings made less than 14 days out add a 15% rush premium.</p>',
 '<p>See every option on our <a href=/events.html>brand events page</a>, or request a quote and we\'ll reply within one business day.</p>',
 '<h2>Book early</h2>',
 '<p>Custom cups need to be ordered about 4 weeks ahead, so for SXSW the real deadline is mid-February. Peak-week dates fill first, and we only run so many bars at once. If you\'re planning an activation, reach out now and we\'ll hold your dates while you finalize.</p>',
 disclaim('SXSW'),
 ]),
 [('When is SXSW 2027?', 'SXSW 2027 runs March 15 to 21, 2027 in Austin, Texas.'),
  ('How much does a coffee bar for a SXSW activation cost?', 'Kahoa\'s Hosted Coffee Bar starts at $3,500 (about 4 hours, 3 baristas). SXSW week carries a 15% peak-week premium. Signature and Flagship activations get a custom quote within 1 business day.'),
  ('Can you brand the cups with our logo?', 'Yes. Custom printed cups are $0.75 per cup with a $450 minimum and need about 4 weeks to make. We also offer menu cards, signage, a branded signature drink and a latte art printer.'),
  ('Can you serve more than one day?', 'Yes. We run multi-day activations and can quote a full SXSW week.'),
  ('How do we hold our dates?', 'A 50% deposit holds your dates, with the balance due 7 days before. Request a quote and we reply within one business day.')],
 [('/events.html', 'Brand activations and Hosted Coffee Bars'), ('/corporate-coffee-catering-austin.html', 'Corporate coffee catering in Austin'), ('/nitro-cold-brew-catering-austin.html', 'Nitro cold brew catering in Austin')],
 ('Hold your SXSW dates', 'Tell us about your activation and we\'ll send a quote within one business day.', '<a class=btn-gold href="/events.html#ev-inquire">Request a quote</a><a class=btn-line href=/events.html>See brand packages</a>'),
 {'name': 'SXSW coffee bar for brand activations', 'type': 'Event coffee catering', 'low': '3500'},
 ('kahoa-festival-booth-line.webp',), '<a class=btn-gold href="/events.html#ev-inquire">Request a quote</a><a class=btn-line href=/events.html>See brand packages</a>'))

# 4. Nitro
urls.append(page('nitro-cold-brew-catering-austin',
 'Nitro Cold Brew Catering Austin | Kifaru Spice Nitro on Tap | Kahoa',
 'Nitro cold brew on tap for Austin events, offices and parties. Kifaru Spice Nitro, our Kenyan cold brew spiced like chai, poured creamy with no milk. Coffee cart from $500.',
 'nitro cold brew catering Austin, nitro coffee bar Austin, cold brew catering Austin, nitro cold brew for events, nitro coffee keg Austin, Kifaru Spice Nitro',
 'Nitro Cold Brew', 'Nitro cold brew on tap in <em>Austin</em>',
 'Kifaru Spice Nitro: Kenyan cold brew spiced the way Kenya takes its chai, poured creamy and cold from the tap.',
 'Kahoa serves nitro cold brew on tap at Austin events. Our Kifaru Spice Nitro is Kenyan cold brew steeped with ginger, cardamom, cinnamon, clove and vanilla bean, then poured through a nitro tap so it comes out velvety with no milk. It\'s included on our Premium and Full Experience coffee carts, and offices can get it by the keg.',
 ''.join([
 '<h2>What makes nitro different</h2>',
 '<p>Nitro cold brew is cold brew infused with nitrogen and poured from a tap. The tiny bubbles give it a creamy texture and a foamy head, a bit like a stout, so it tastes rich and smooth without milk or sugar. Watching it cascade in the cup is half the fun, and it always draws a crowd.</p>',
 '<h2>Kifaru Spice: our cold brew</h2>',
 '<p>Kifaru Spice is made from our single-origin Kenyan coffee, steeped with ginger, cardamom, cinnamon, clove and vanilla bean. It\'s spiced the way Kenya takes its chai, so it runs a little closer to home than any cold brew you\'ve had. We pour it two ways: still Kifaru Spice Cold Brew, and Kifaru Spice Nitro.</p>',
 fig('kahoa-guests-nitro-tap.webp', 1400, 1867, 'Guests watching Kifaru Spice Nitro pour from the tap at the Kahoa Coffee booth', 'Kifaru Spice Nitro pouring from the tap.', '1400/1100'),
 '<h2>Any coffee drink, made nitro</h2>',
 '<p>With nitro on the cart, our baristas can turn the signature menu into nitro versions: a nitro float with vanilla sweet cream, a nitro Kahawa Tamu layered over sweetened condensed milk, a nitro mocha with dark chocolate and Kifaru spices. Kids and guests skipping caffeine keep the hot cocoas, teas and herbal steamer.</p>',
 '<h2>How to get nitro at your event</h2>', PKG_TABLE,
 '<p>Essentials comes with Kifaru Spice Cold Brew on tap. Premium and Full Experience let you choose cold brew, nitro or both. Coffee Break can add Kifaru Spice Cold Brew for $75.</p>',
 '<h2>Nitro for your office, by the keg</h2>',
 '<p>Want cold brew on tap every day, not just at events? Our <a href=/vip-kegs.html>keg program</a> delivers 5-gallon kegs to Austin offices, hotels and restaurants, with a kegerator lease if you need one.</p>',
 ]),
 [('Do you cater nitro cold brew in Austin?', 'Yes. Kifaru Spice Nitro pours from the tap on our Premium and Full Experience coffee carts. Packages start at $500, and cold brew is on tap from Essentials ($750) up.'),
  ('What is Kifaru Spice Nitro?', 'Kahoa\'s Kenyan cold brew, steeped with ginger, cardamom, cinnamon, clove and vanilla bean and poured through a nitro tap, so it is creamy with no milk.'),
  ('Does nitro cold brew have milk in it?', 'No. The creamy texture comes from nitrogen, not dairy. We can add a vanilla sweet cream float or oat milk if guests want it.'),
  ('Can our office get nitro cold brew regularly?', 'Yes. Our keg program delivers 5-gallon cold brew kegs to Austin offices, with a kegerator lease if you need one.'),
  ('Can you serve both hot coffee and nitro?', 'Yes. Our espresso bar packages serve hot drinks alongside cold brew and nitro on tap.')],
 [('/coffee-cart.html', 'All coffee cart packages and the full drink menu'), ('/vip-kegs.html', 'Cold brew kegs for your office'), ('/brew-guide.html', 'How to make Kifaru Spice Cold Brew at home')],
 ('Put nitro on tap at your event', 'Book a coffee cart with Kifaru Spice Nitro online, or ask for a free quote.'),
 {'name': 'Nitro cold brew catering in Austin', 'type': 'Nitro cold brew catering', 'low': '500', 'high': '1850'},
 ('kahoa-guests-nitro-tap.webp',), BOOK))

# 5. ACL Fest 2027
urls.append(page('acl-fest-brand-activation-coffee',
 'ACL Fest 2027 Brand Activation Coffee Bar | Austin | Kahoa Coffee',
 'Branded coffee bars for brand houses, lounges and parties during ACL Fest 2027 (October 1 to 3 and 8 to 10) in Austin. Kenyan cold brew, nitro and custom cups. From $3,500.',
 'ACL Fest brand activation, ACL Fest 2027 activation, Austin City Limits brand activation coffee, ACL week coffee bar, experiential marketing Austin ACL, ACL Fest party catering coffee',
 'ACL Fest 2027 &middot; Oct 1&ndash;3 &amp; 8&ndash;10', 'Coffee for your <em>ACL Fest</em> activation',
 'A branded coffee bar for the two biggest weekends of Austin\'s fall, built to pull people in before, between and after the music.',
 'Kahoa runs branded coffee bars for brand houses, lounges, hospitality suites and parties during ACL Fest weeks in Austin: espresso, Kifaru Spice Cold Brew and Nitro on tap, custom cups and your logo on the foam. The Hosted Coffee Bar starts at $3,500 for about 4 hours with 3 baristas and no guest cap. ACL Fest 2027 runs October 1 to 3 and October 8 to 10, and ACL weekends carry a 15% peak-week premium.',
 ''.join([
 '<h2>Why coffee works during ACL</h2>',
 '<p>ACL weekends start early and end late. Guests at a brand house or rooftop party want a real coffee to get going, and a cold one when the afternoon heats up. A coffee bar gives people a reason to walk into your space, stay for a conversation and leave holding a cup with your logo on it.</p>',
 fig('kahoa-festival-booth-line.webp', 1400, 1867, 'A long line of guests at the Kahoa Coffee booth at an Austin coffee festival', 'A coffee line at the Austin Coffee Festival, where we served around 2,000 cups over two days.', '1400/1150'),
 EV_WHAT,
 '<h2>Two weekends, one plan</h2>',
 '<p>ACL Fest runs two weekends in a row, so many brands activate on both. We can quote a single day, one weekend or both, and keep the same menu, cups and signage across all of it. Iced drinks and nitro move fastest in early October, so we plan the menu around cold drinks first.</p>',
 '<h2>Packages</h2>', EV_PKGS,
 '<h2>Book early</h2>',
 '<p>Custom cups take about 4 weeks to make, so plan to lock your design by late August. ACL weekends are peak dates for every event vendor in Austin, and we only run so many bars at once. If your dates are set, ask for a quote now and we\'ll hold them while you finalize.</p>',
 disclaim('Austin City Limits Music Festival and ACL Fest'),
 ]),
 [('When is ACL Fest 2027?', 'ACL Fest 2027 is set for two weekends in Zilker Park, Austin: October 1 to 3 and October 8 to 10, 2027.'),
  ('How much does a coffee bar for an ACL activation cost?', 'Kahoa\'s Hosted Coffee Bar starts at $3,500 (about 4 hours, 3 baristas, no guest cap). ACL weekends carry a 15% peak-week premium. Signature and Flagship activations get a custom quote within 1 business day.'),
  ('Do you serve inside Zilker Park during the festival?', 'We serve private brand and corporate events held around ACL weeks, such as brand houses, lounges, hospitality suites and parties. Vendors inside the festival grounds are chosen by the festival organizers.'),
  ('Can you do both ACL weekends?', 'Yes. We can quote one day, one weekend or both, with the same branded cups, menu and signage throughout.'),
  ('Can you put our logo on the cups?', 'Yes. Custom printed cups are $0.75 per cup with a 600-cup minimum ($450) and take about 4 weeks. Our latte art printer can also put your logo on the foam of each latte.')],
 [('/events.html', 'Brand activations and Hosted Coffee Bars'), ('/f1-austin-coffee-catering.html', 'Coffee for F1 week in Austin'), ('/sxsw-coffee-catering.html', 'SXSW 2027 coffee bars')],
 ('Hold your ACL dates', 'Tell us about your activation and we\'ll send a quote within one business day.', EV_BTNS),
 {'name': 'ACL Fest brand activation coffee bar', 'type': 'Event coffee catering', 'low': '3500'},
 ('kahoa-festival-booth-line.webp',), EV_BTNS))

# 6. F1 Austin 2027
urls.append(page('f1-austin-coffee-catering',
 'F1 Austin 2027 Coffee Catering & Brand Activations | COTA Week | Kahoa',
 'Branded coffee bars for hospitality suites, brand activations and parties during United States Grand Prix week in Austin (October 22 to 24, 2027). Kenyan cold brew and nitro. From $3,500.',
 'F1 Austin coffee catering, COTA coffee catering, United States Grand Prix brand activation, F1 week Austin activation, Formula 1 Austin hospitality coffee, experiential marketing F1 Austin',
 'F1 Week Austin &middot; Oct 22&ndash;24, 2027', 'Coffee for <em>F1 week</em> in Austin',
 'A premium coffee bar for hospitality suites, brand activations and race-week parties, from downtown to Circuit of the Americas.',
 'Kahoa brings branded coffee bars to hospitality suites, corporate events, brand activations and parties during United States Grand Prix week in Austin, including events near Circuit of the Americas. Expect espresso, Kifaru Spice Cold Brew and Nitro on tap, custom cups and your logo on the foam. The Hosted Coffee Bar starts at $3,500, and Formula 1 weekends carry a 15% peak-week premium. The 2027 race weekend is October 22 to 24.',
 ''.join([
 '<h2>Built for race-week hospitality</h2>',
 '<p>F1 week brings guests who expect the details to be right. A barista-made latte with your logo printed on the foam, served from a branded bar, fits right in next to the rest of a premium hospitality setup. It also keeps guests in your suite or lounge longer, which is the point.</p>',
 fig('kahoa-office-cart-lake-view.webp', 1400, 1050, 'The Kahoa coffee cart set up in a high-rise office overlooking Lady Bird Lake in Austin', 'Our cart set up for a corporate event above Lady Bird Lake.'),
 EV_WHAT,
 '<h2>Where we serve during F1 week</h2>',
 '<p>We work private events across Austin during race week: downtown brand activations, corporate hospitality suites, client dinners, watch parties and team or sponsor events. Circuit of the Americas is within our service area. For anything on the track property, the venue and event organizers set the rules for outside vendors, so we work through you and your venue contact to get set up.</p>',
 '<h2>Packages</h2>', EV_PKGS,
 '<h2>Book early</h2>',
 '<p>Race week is one of the busiest weeks of the year in Austin, and Formula 1 weekends carry our 15% peak-week premium. Custom cups take about 4 weeks to make, so plan your design by late September. If your dates are set, request a quote now and we\'ll hold them.</p>',
 disclaim('Formula 1, F1 and United States Grand Prix'),
 ]),
 [('When is the 2027 United States Grand Prix in Austin?', 'The 2027 United States Grand Prix weekend at Circuit of the Americas in Austin is scheduled for October 22 to 24, 2027.'),
  ('How much does a coffee bar for an F1 week event cost?', 'Kahoa\'s Hosted Coffee Bar starts at $3,500 (about 4 hours, 3 baristas, no guest cap). Formula 1 weekends carry a 15% peak-week premium. Signature and Flagship activations get a custom quote within 1 business day.'),
  ('Do you serve at Circuit of the Americas?', 'Circuit of the Americas is within our service area. Events on the track property follow the venue\'s rules for outside vendors, so we coordinate through you and your venue contact.'),
  ('Can you serve a hospitality suite for several days?', 'Yes. We run multi-day events and can quote the full race weekend.'),
  ('Can you brand the coffee bar for our company?', 'Yes: custom printed cups, menu cards, signage, a branded signature drink and a latte art printer that puts your logo on every latte.')],
 [('/events.html', 'Brand activations and Hosted Coffee Bars'), ('/acl-fest-brand-activation-coffee.html', 'Coffee for your ACL Fest activation'), ('/corporate-coffee-catering-austin.html', 'Corporate coffee catering in Austin')],
 ('Hold your race-week dates', 'Tell us about your event and we\'ll send a quote within one business day.', EV_BTNS),
 {'name': 'F1 week coffee bar for hospitality and brand activations', 'type': 'Event coffee catering', 'low': '3500'},
 ('kahoa-office-cart-lake-view.webp',), EV_BTNS))

# 7. Rodeo Austin 2027
urls.append(page('rodeo-austin-coffee-catering',
 'Rodeo Austin 2027 Coffee Catering & Brand Activations | Kahoa Coffee',
 'Coffee bars for sponsor events, brand activations and parties around Rodeo Austin 2027 (March 12 to 27). Espresso, Kenyan cold brew and nitro. Coffee cart from $500, brand bars from $3,500.',
 'Rodeo Austin coffee catering, Rodeo Austin brand activation, Rodeo Austin 2027 sponsor event, coffee cart Rodeo Austin, Texas rodeo event coffee bar, experiential marketing Austin March',
 'Rodeo Austin 2027 &middot; March 12&ndash;27', 'Coffee for <em>Rodeo Austin</em> season',
 'A Texas-sized coffee bar for sponsor nights, client events and parties during Rodeo Austin.',
 'Kahoa brings coffee bars to sponsor events, client hospitality, brand activations and parties around Rodeo Austin. Smaller events can book a coffee cart from $500. Brand activations start at $3,500 for the Hosted Coffee Bar: about 4 hours, 3 baristas and no guest cap. Rodeo Austin 2027 runs March 12 to 27 and overlaps with SXSW (March 15 to 21), so March dates fill fast.',
 ''.join([
 '<h2>Two ways to bring coffee to rodeo season</h2>',
 '<p><strong>For client nights and smaller sponsor events,</strong> our coffee cart packages run from $500 to $1,850 and cover about 30 to 150+ guests. <strong>For brand activations and big public crowds,</strong> our brand packages start at $3,500 and are built for hundreds of cups an hour.</p>',
 fig('kahoa-team-festival-booth.webp', 1400, 1050, 'The Kahoa Coffee team at their festival booth with cold brew taps and Kenyan coffee', 'The Kahoa team at a festival booth, with Kifaru Spice Cold Brew on tap.'),
 EV_WHAT,
 '<h2>Coffee cart packages</h2>', PKG_TABLE,
 '<h2>Brand activation packages</h2>', EV_PKGS,
 '<h2>March is the busiest month</h2>',
 '<p>Rodeo Austin and SXSW share the middle of March in 2027, so our calendar fills from both sides. Custom cups take about 4 weeks to make, so plan your design by mid-February. If you know your dates, reach out now.</p>',
 disclaim('Rodeo Austin'),
 ]),
 [('When is Rodeo Austin 2027?', 'Rodeo Austin 2027 runs March 12 to 27, 2027 at the Travis County Expo Center in Austin.'),
  ('How much does a coffee bar for a Rodeo Austin event cost?', 'Coffee cart packages start at $500 for smaller events. Brand activations start at $3,500 for the Hosted Coffee Bar (about 4 hours, 3 baristas, no guest cap). Prices are before 8.25% sales tax.'),
  ('Do you serve inside the Rodeo Austin fairgrounds?', 'We serve private sponsor, client and brand events around Rodeo Austin. Vendors inside the fairgrounds are chosen by Rodeo Austin, so for anything on site we coordinate through you and the event organizers.'),
  ('Can you serve during SXSW and Rodeo Austin at the same time?', 'Both events overlap in mid-March, and we only run so many bars at once. Book early to hold your dates.'),
  ('Can you add our logo?', 'Yes. Custom printed cups are $0.75 per cup with a 600-cup minimum ($450) and take about 4 weeks. Custom logo sleeves and a latte art printer are also available.')],
 [('/coffee-cart.html', 'All coffee cart packages and the full drink menu'), ('/events.html', 'Brand activations and Hosted Coffee Bars'), ('/sxsw-coffee-catering.html', 'SXSW 2027 coffee bars')],
 ('Hold your March dates', 'Tell us about your event and we\'ll send a quote within one business day.', EV_BTNS),
 {'name': 'Rodeo Austin event coffee catering', 'type': 'Event coffee catering', 'low': '500'},
 ('kahoa-team-festival-booth.webp',), EV_BTNS))

# 8. San Antonio brand activations
urls.append(page('san-antonio-brand-activation-coffee',
 'Brand Activation Coffee Bar San Antonio | Fiesta, Conventions & Events | Kahoa',
 'Branded coffee bars for brand activations, conventions, Fiesta San Antonio 2027 (April 15 to 25) events and corporate parties in San Antonio. Kenyan cold brew and nitro. From $3,500.',
 'brand activation San Antonio, experiential marketing San Antonio, coffee catering San Antonio, Fiesta San Antonio brand activation, San Antonio convention coffee bar, coffee cart San Antonio corporate',
 'San Antonio &middot; Fiesta 2027: April 15&ndash;25', 'Brand activation coffee bars in <em>San Antonio</em>',
 'The same branded coffee bar we run at Austin\'s biggest weeks, brought down I-35 for your San Antonio event.',
 'Kahoa brings branded coffee bars to brand activations, conventions, corporate events and parties in San Antonio: baristas, espresso drinks, Kifaru Spice Cold Brew and Nitro on tap, custom cups and your logo on the foam. The Hosted Coffee Bar starts at $3,500 for about 4 hours with 3 baristas and no guest cap. Travel is free within 30 miles of Austin, then $1.50 a mile, and it\'s included in your quote.',
 ''.join([
 '<h2>Big weeks in San Antonio</h2><ul>',
 '<li><strong>Fiesta San Antonio, April 15 to 25, 2027.</strong> Eleven days of parades, parties and celebrations across the city.</li>',
 '<li><strong>San Antonio Stock Show &amp; Rodeo, February 11 to 28, 2027.</strong> Weeks of sponsor nights and client hospitality.</li>',
 '<li><strong>Conventions, trade shows and corporate events</strong> all year, where a coffee bar draws people to your booth.</li></ul>',
 fig('kahoa-office-cart-team.webp', 1400, 1867, 'Two members of the Kahoa Coffee team smiling behind the Kahoa coffee cart', 'The Kahoa team behind our coffee cart at a corporate event.', '1400/1500'),
 EV_WHAT,
 '<h2>Packages</h2>', EV_PKGS,
 '<h2>Smaller events in San Antonio</h2>',
 '<p>Planning an office morning, a wedding or a private party instead? Our <a href=/coffee-cart.html>coffee cart packages</a> start at $500 and also travel to San Antonio, New Braunfels and San Marcos. Mileage beyond 30 miles of Austin is added to your quote.</p>',
 '<h2>Book early</h2>',
 '<p>Custom cups take about 4 weeks to make. For Fiesta, that means locking your design by mid-March. Request a quote and we\'ll reply within one business day.</p>',
 disclaim('Fiesta and Fiesta San Antonio'),
 ]),
 [('Do you do brand activations in San Antonio?', 'Yes. Kahoa brings its brand activation coffee bar to San Antonio, New Braunfels, San Marcos and across Central Texas. The Hosted Coffee Bar starts at $3,500.'),
  ('Do you charge travel to San Antonio?', 'Travel is free within 30 miles of Austin, then $1.50 a mile. We include it in your quote so there are no surprises.'),
  ('When is Fiesta San Antonio 2027?', 'Fiesta San Antonio 2027 runs April 15 to 25, 2027.'),
  ('Can you serve a convention or trade show booth in San Antonio?', 'Yes. A coffee bar at your booth brings people in and keeps them there long enough to talk. We can quote single days or the full show.'),
  ('Can you brand the cups with our logo?', 'Yes. Custom printed cups are $0.75 per cup with a 600-cup minimum ($450) and take about 4 weeks. We also offer menu cards, signage, a branded signature drink and a latte art printer.')],
 [('/events.html', 'Brand activations and Hosted Coffee Bars'), ('/coffee-cart.html', 'Coffee cart packages, including San Antonio'), ('/corporate-coffee-catering-austin.html', 'Corporate coffee catering')],
 ('Bring the coffee bar to San Antonio', 'Tell us about your event and we\'ll send a quote within one business day.', EV_BTNS),
 {'name': 'Brand activation coffee bar in San Antonio', 'type': 'Event coffee catering', 'low': '3500', 'area': ['San Antonio', 'New Braunfels', 'San Marcos', 'Austin']},
 ('kahoa-office-cart-team.webp',), EV_BTNS))
print('\n'.join(urls))

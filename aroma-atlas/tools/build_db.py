"""Builds data/fragrances.json — the curated Aroma Atlas database.

Notes follow the houses' published pyramids (as commonly listed on fragrance sites); accords,
seasons, occasions and performance are editorial judgments on a simple scale. "inspired_by"
only links clones that the clone house or the fragrance community widely compares to the
original — when unsure, no link is made. Run:  python tools/build_db.py
"""
import json
import os
import re

ROWS = []
SEASONS = {"Sp": "spring", "Su": "summer", "F": "fall", "W": "winter"}


def slug(house, name):
    import unicodedata
    t = unicodedata.normalize("NFKD", f"{house} {name}").encode("ascii", "ignore").decode().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def F(name, house, price, accords, top, heart, base, seasons, time, occasions, lon, proj,
      inspired_by=None, blurb="", gender="masculine"):
    acc = {}
    for part in accords.split(","):
        k, v = part.split(":")
        acc[k.strip()] = int(v)
    seas = [v for k, v in SEASONS.items() if re.search(rf"{k}(?![a-z])", seasons)]
    ROWS.append({
        "id": slug(house, name), "name": name, "house": house, "price": price,
        "accords": acc,
        "notes": {"top": [n.strip() for n in top.split(",") if n.strip()],
                  "heart": [n.strip() for n in heart.split(",") if n.strip()],
                  "base": [n.strip() for n in base.split(",") if n.strip()]},
        "seasons": seas,
        "time": [t for t, c in (("day", "D"), ("night", "N")) if c in time],
        "occasions": [o.strip() for o in occasions.split(",")],
        "longevity": lon, "projection": proj,
        "inspired_by": inspired_by, "blurb": blurb, "gender": gender, "source": "curated",
    })


# ---------------------------------------------------------------- originals (designer & niche)
F("Aventus", "Creed", "$$$$", "fruity:95,smoky:70,woody:75,fresh:60,musky:55,citrus:50",
  "pineapple, bergamot, black currant, apple", "birch, patchouli, jasmine, rose", "musk, oakmoss, ambergris, vanilla",
  "Sp Su F", "DN", "office,date,casual,formal", 4, 4,
  blurb="The smoky-pineapple benchmark that half the clone market is built around.")
F("Silver Mountain Water", "Creed", "$$$$", "fresh:90,citrus:75,green:60,musky:60,fruity:40,woody:35",
  "bergamot, mandarin", "green tea, black currant", "musk, petitgrain, sandalwood",
  "Sp Su", "D", "office,casual,gym", 3, 3,
  blurb="Cold, clean tea-and-citrus air — a crisp mountain-stream feel.")
F("Millésime Impérial", "Creed", "$$$$", "aquatic:85,citrus:75,fresh:70,fruity:45,woody:40,musky:40",
  "bergamot, lemon, fruity notes", "sea salt, iris", "sea notes, musk, woody notes",
  "Sp Su", "D", "office,casual,outdoor", 3, 3,
  blurb="Salty citrus and soft iris — a polished beach-day scent.")
F("Green Irish Tweed", "Creed", "$$$$", "green:90,fresh:75,woody:55,powdery:45,aromatic:45",
  "lemon verbena, peppermint", "iris, violet leaf", "sandalwood, ambergris",
  "Sp Su", "D", "office,formal,casual", 3, 3,
  blurb="Cut grass, violet leaf and iris — the original gentleman's green.")
F("Baccarat Rouge 540", "Maison Francis Kurkdjian", "$$$$",
  "amber:95,woody:75,sweet:65,warm spicy:50,floral:35,musky:40",
  "saffron, jasmine", "amberwood, ambergris", "fir resin, cedar",
  "F W Sp", "DN", "date,formal,club,casual", 5, 5,
  blurb="Burnt-sugar saffron and airy amberwood — instantly recognizable, very loud.", gender="unisex")
F("Grand Soir", "Maison Francis Kurkdjian", "$$$$", "amber:100,balsamic:70,vanilla:60,warm spicy:40,sweet:40",
  "labdanum", "benzoin, amber", "tonka bean, vanilla",
  "F W", "N", "date,formal", 5, 4,
  blurb="Glowing, resinous amber — a candlelit winter evening.", gender="unisex")
F("Tobacco Vanille", "Tom Ford", "$$$$", "tobacco:100,vanilla:85,warm spicy:70,sweet:60,fruity:35,woody:35",
  "tobacco leaf, spicy notes", "vanilla, cacao, tonka bean, tobacco blossom", "dried fruits, woody notes",
  "F W", "N", "date,formal,casual", 5, 4,
  blurb="Rich pipe tobacco, vanilla and dried fruit — cozy and opulent.", gender="unisex")
F("Oud Wood", "Tom Ford", "$$$$", "woody:95,oud:80,warm spicy:55,amber:40,smoky:35,aromatic:30",
  "oud, rosewood, cardamom, Chinese pepper", "sandalwood, vetiver", "tonka bean, amber",
  "F W Sp", "DN", "office,date,formal", 3, 3,
  blurb="Smooth, polished oud — refined rather than barnyard.", gender="unisex")
F("Lost Cherry", "Tom Ford", "$$$$", "cherry:100,sweet:80,almond:60,fruity:60,boozy:45,balsamic:35",
  "black cherry, cherry liqueur, bitter almond", "Turkish rose, jasmine sambac", "Peru balsam, tonka bean, sandalwood, vetiver, cedar",
  "F W", "N", "date,club", 4, 4, blurb="Boozy black cherry and almond — sweet and decadent.", gender="unisex")
F("Ombré Leather", "Tom Ford", "$$$", "leather:100,animalic:45,woody:45,earthy:40,warm spicy:35,floral:25",
  "cardamom", "leather, jasmine sambac", "amber, moss, patchouli",
  "F W Sp", "DN", "date,casual,club", 4, 4, blurb="Soft suede and cardamom — rugged desert leather.", gender="unisex")
F("Noir Extreme", "Tom Ford", "$$$", "vanilla:85,warm spicy:75,gourmand:65,amber:60,floral:35,woody:40",
  "cardamom, nutmeg, saffron, mandarin", "kulfi, rose, orange blossom, jasmine", "vanilla, amber, sandalwood, woody notes",
  "F W", "N", "date,formal", 4, 3, blurb="Spiced Indian kulfi dessert — creamy, warm and classy.")
F("Sauvage", "Dior", "$$$", "fresh spicy:95,aromatic:75,citrus:60,amber:55,woody:45,lavender:35",
  "Calabrian bergamot, pepper", "Sichuan pepper, lavender, pink pepper, vetiver, patchouli, geranium, elemi", "ambroxan, cedar, labdanum",
  "Sp Su F", "DN", "office,casual,club,gym", 4, 4, blurb="Peppery bergamot over ambroxan — the world's best-selling crowd pleaser.")
F("Sauvage Elixir", "Dior", "$$$$", "warm spicy:95,lavender:70,amber:65,woody:60,fresh spicy:45,sweet:35",
  "grapefruit, cinnamon, nutmeg, cardamom", "lavender", "licorice, sandalwood, amber, patchouli, Haitian vetiver",
  "F W", "N", "date,club,formal", 5, 5, blurb="Dense cinnamon-lavender spice — a powerhouse Sauvage.")
F("Dior Homme Intense", "Dior", "$$$", "powdery:95,iris:90,woody:55,floral:45,earthy:35",
  "lavender", "iris, ambrette, pear", "Virginia cedar, vetiver",
  "F W", "DN", "office,formal,date", 4, 3, blurb="Lipstick-iris elegance — the classic suit-and-tie scent.")
F("Bleu de Chanel EDP", "Chanel", "$$$", "citrus:85,woody:80,aromatic:60,fresh spicy:55,amber:45,incense:40",
  "grapefruit, lemon, mint, pink pepper, bergamot, aldehydes, coriander", "ginger, jasmine, nutmeg, melon",
  "incense, amber, cedar, sandalwood, patchouli, labdanum, white musk",
  "Sp Su F W", "DN", "office,formal,date,casual", 4, 3, blurb="Clean citrus-incense woods — the safest blind buy in fragrance.")
F("Y Eau de Parfum", "Yves Saint Laurent", "$$$", "aromatic:85,fruity:65,fresh spicy:60,amber:60,woody:55,sweet:40",
  "apple, ginger, bergamot", "sage, juniper berries, geranium", "amberwood, tonka bean, cedar, vetiver, olibanum",
  "Sp F W", "DN", "office,date,club,casual", 4, 4, blurb="Apple-sage freshness on a sweet amber base — modern and versatile.")
F("Stronger With You", "Emporio Armani", "$$", "warm spicy:85,sweet:75,vanilla:65,lavender:55,aromatic:45,woody:35",
  "cardamom, pink pepper, violet leaf, mint", "sage, cinnamon, lavender, pineapple", "chestnut, vanilla, amberwood",
  "F W", "N", "date,casual,club", 4, 3, blurb="Candied chestnut and vanilla — the cozy date-night staple.")
F("Acqua di Giò Profumo", "Giorgio Armani", "$$$", "aquatic:95,aromatic:75,citrus:55,incense:50,fresh spicy:40,earthy:35",
  "sea notes, bergamot", "geranium, sage, rosemary", "patchouli, incense",
  "Sp Su", "D", "office,casual,formal,outdoor", 3, 3, blurb="Darker, incense-tinged aquatic — a grown-up summer scent.")
F("Luna Rossa Carbon", "Prada", "$$", "aromatic:85,lavender:70,fresh spicy:60,metallic:50,amber:50,woody:40",
  "bergamot, pepper", "lavender, metallic notes", "patchouli, ambroxan, dry wood",
  "Sp Su F", "D", "office,gym,casual", 4, 3, blurb="Clean, almost soapy lavender-ambroxan — easy everyday wear.")
F("Born in Roma Uomo Intense", "Valentino", "$$$", "vanilla:90,lavender:70,woody:55,sweet:55,warm spicy:40",
  "lavender", "vanilla", "vetiver, woody notes",
  "F W", "N", "date,club,casual", 4, 4, blurb="Lavender-vanilla, smooth and sweet — a compliment magnet.")
F("Ultra Male", "Jean Paul Gaultier", "$$", "sweet:90,fruity:70,vanilla:70,lavender:60,warm spicy:50,aromatic:40",
  "pear, mint, bergamot, lemon", "cinnamon, clary sage, caraway, lavender", "black vanilla husk, amber, patchouli, cedar",
  "F W", "N", "club,date,casual", 4, 5, blurb="Sticky-sweet pear and vanilla — built for the club.")
F("Le Male Elixir", "Jean Paul Gaultier", "$$", "honey:85,vanilla:80,lavender:70,tobacco:55,sweet:65,amber:50",
  "lavender, mint", "vanilla, benzoin", "honey, tonka bean, tobacco",
  "F W", "N", "date,club", 5, 5, blurb="Honeyed lavender-tobacco — dense, sweet and very long-lasting.")
F("Le Beau", "Jean Paul Gaultier", "$$", "coconut:95,woody:70,sweet:60,fresh:50,citrus:40,tropical:50",
  "bergamot", "coconut", "tonka bean, woody notes",
  "Sp Su", "D", "casual,outdoor,date", 3, 4, blurb="Creamy coconut and tonka — a vacation in a bottle.")
F("1 Million", "Paco Rabanne", "$$", "warm spicy:85,sweet:75,leather:55,citrus:50,amber:45,woody:40",
  "grapefruit, mint, blood mandarin", "rose, cinnamon, spicy notes", "leather, woody notes, amber, Indian patchouli",
  "F W", "N", "club,date", 4, 4, blurb="Cinnamon-sweet leather — the classic going-out scent.")
F("Eros", "Versace", "$$", "fresh:75,sweet:80,vanilla:65,aromatic:60,fruity:50,amber:45",
  "mint, green apple, lemon", "tonka bean, ambroxan, geranium", "Madagascar vanilla, vetiver, oakmoss, cedar",
  "F W Sp", "N", "club,date,casual", 4, 5, blurb="Mint, green apple and vanilla — loud, young and fun.")
F("Spicebomb", "Viktor&Rolf", "$$", "warm spicy:95,tobacco:55,leather:50,fresh spicy:50,woody:45,citrus:35",
  "pink pepper, bergamot, grapefruit, elemi", "cinnamon, saffron, chili", "tobacco, vetiver, leather",
  "F W", "DN", "casual,date", 3, 3, blurb="A grenade of warm spices — cinnamon, chili and tobacco.")
F("Spicebomb Extreme", "Viktor&Rolf", "$$", "tobacco:85,vanilla:80,warm spicy:85,lavender:45,sweet:55,woody:35",
  "black pepper, grapefruit", "cinnamon, saffron, lavender, cumin", "tobacco, vanilla, bourbon vanilla",
  "F W", "N", "date,club,casual", 5, 4, blurb="Spiced tobacco-vanilla — a budget-friendly cousin of Tobacco Vanille.")
F("Layton", "Parfums de Marly", "$$$$", "fresh spicy:70,lavender:70,fruity:65,vanilla:65,woody:55,warm spicy:50",
  "apple, lavender, bergamot, mandarin", "geranium, violet, jasmine", "vanilla, cardamom, sandalwood, pepper, guaiac wood, patchouli",
  "F W Sp", "DN", "date,office,formal,casual", 5, 4, blurb="Apple-lavender over creamy vanilla woods — the do-it-all niche pick.")
F("Herod", "Parfums de Marly", "$$$$", "tobacco:95,warm spicy:75,vanilla:65,woody:55,incense:45,sweet:45",
  "cinnamon, pepper", "tobacco leaf, osmanthus, incense, labdanum", "vanilla, iso E super, musk, cypriol, cedar",
  "F W", "N", "date,formal,casual", 4, 3, blurb="Cinnamon-spiced tobacco and vanilla — smooth and gentlemanly.")
F("Pegasus", "Parfums de Marly", "$$$$", "almond:90,vanilla:80,powdery:65,lavender:55,sweet:60,woody:40",
  "heliotrope, cumin, bergamot", "bitter almond, lavender, jasmine", "vanilla, sandalwood, amber",
  "F W Sp", "DN", "date,office,casual", 4, 3, blurb="Creamy almond-vanilla — soft, warm and comforting.")
F("Erba Pura", "Xerjoff", "$$$$", "fruity:95,citrus:75,sweet:70,musky:65,vanilla:55,amber:45",
  "Sicilian orange, Calabrian lemon, bergamot", "fruits", "white musk, Madagascar vanilla, amber",
  "Sp Su F", "DN", "casual,club,date", 5, 5, blurb="A loud basket of juicy fruit over musk — divisive and huge.", gender="unisex")
F("Naxos", "Xerjoff", "$$$$", "honey:90,tobacco:75,lavender:70,sweet:65,warm spicy:50,citrus:40",
  "lavender, bergamot, lemon", "honey, cinnamon, cashmeran, jasmine", "tobacco leaf, vanilla, tonka bean",
  "F W", "DN", "date,formal,casual", 4, 3, blurb="Honeyed tobacco and lavender — a Sicilian-sunset classic.")
F("Casamorati Lira", "Xerjoff", "$$$$", "sweet:85,caramel:75,lavender:60,citrus:55,vanilla:65,warm spicy:45",
  "bergamot, blood orange, lavender", "cinnamon, licorice, jasmine", "caramel, vanilla, musk",
  "F W", "DN", "date,casual", 4, 3, blurb="Caramel, citrus and licorice — a glossy Italian dessert.", gender="unisex")
F("Oud for Greatness", "Initio", "$$$$", "oud:95,warm spicy:70,lavender:50,woody:65,earthy:45,musky:40",
  "saffron, nutmeg, lavender", "agarwood (oud)", "patchouli, musk",
  "F W", "N", "formal,date,club", 5, 5, blurb="Saffron-spiced oud — commanding and long-lasting.", gender="unisex")
F("Santal 33", "Le Labo", "$$$$", "woody:95,leather:55,powdery:45,warm spicy:45,earthy:40,smoky:35",
  "violet, cardamom", "iris, ambrox, papyrus", "Australian sandalwood, cedar, leather",
  "Sp F W", "D", "office,casual", 4, 3, blurb="Dry sandalwood, leather and violet — the cool-downtown signature.", gender="unisex")
F("Hacivat", "Nishane", "$$$$", "fruity:85,woody:75,citrus:60,green:55,fresh:55,earthy:45",
  "pineapple, grapefruit, bergamot", "cedar, patchouli, jasmine", "oakmoss, woody notes",
  "Sp Su F", "D", "office,casual,outdoor", 5, 4, blurb="Sharp pineapple and oakmoss — a drier, louder Aventus-style scent.", gender="unisex")
F("Angels' Share", "Kilian", "$$$$", "boozy:95,warm spicy:80,sweet:75,vanilla:60,woody:45,gourmand:60",
  "cognac", "cinnamon, tonka bean, oak", "praline, vanilla, sandalwood",
  "F W", "N", "date,formal,casual", 4, 4, blurb="Cognac, cinnamon and praline — like a warm apple-pie liqueur.", gender="unisex")
F("Love, Don't Be Shy", "Kilian", "$$$$", "sweet:95,vanilla:80,floral:65,citrus:45,powdery:40,caramel:55",
  "neroli, bergamot, pink pepper", "orange blossom, jasmine, honeysuckle, rose, iris", "marshmallow, vanilla, caramel, musk, labdanum",
  "F W Sp", "DN", "date,casual", 4, 4, blurb="Toasted marshmallow and orange blossom.", gender="feminine")
F("Imagination", "Louis Vuitton", "$$$$", "citrus:95,tea:65,fresh spicy:55,woody:50,aromatic:45,amber:40",
  "citron, Calabrian bergamot, Sicilian orange", "ginger, neroli, cinnamon, black tea", "ambroxan, guaiac wood, olibanum",
  "Sp Su", "D", "office,formal,casual", 3, 3, blurb="Sparkling citrus over black tea — clean luxury.")
F("Afternoon Swim", "Louis Vuitton", "$$$$", "citrus:100,fresh:80,aquatic:50,fresh spicy:40,musky:35",
  "mandarin, bergamot, orange", "ginger", "ambergris",
  "Sp Su", "D", "casual,outdoor,gym", 3, 3, blurb="A blast of fresh-squeezed orange — pure summer.", gender="unisex")
F("California Dream", "Louis Vuitton", "$$$$", "citrus:80,fresh spicy:55,amber:55,floral:45,musky:45,sweet:40",
  "mandarin, pink pepper", "neroli", "ambrette, benzoin",
  "Sp Su F", "D", "casual,date,outdoor", 3, 3, blurb="Golden-hour mandarin and soft amber — a West Coast sunset.", gender="unisex")
F("City of Stars", "Louis Vuitton", "$$$$", "citrus:95,fruity:60,floral:50,musky:50,woody:40,fresh spicy:35",
  "blood orange, lemon, tangerine, lime, bergamot", "pink pepper, tiara flower", "sandalwood, red ambrette seed",
  "Sp Su F", "DN", "casual,date,club", 3, 3, blurb="Bright, juicy citrus under city lights.", gender="unisex")
F("Pacific Chill", "Louis Vuitton", "$$$$", "citrus:75,green:70,fresh:70,aromatic:60,fruity:50,aquatic:35",
  "mint, basil, black currant, lemon, orange", "carrot seed, apricot, fig, coriander", "ambrette, vetiver",
  "Sp Su", "D", "casual,gym,outdoor", 3, 3, blurb="A green detox smoothie — mint, basil and juicy citrus.", gender="unisex")
F("Ombre Nomade", "Louis Vuitton", "$$$$", "oud:95,fruity:60,rose:55,smoky:60,incense:55,woody:65",
  "raspberry, rose", "oud, incense, birch", "benzoin, geranium, saffron, amberwood",
  "F W", "N", "formal,date", 5, 5, blurb="Raspberry-laced smoky oud — dark, rich and expensive.", gender="unisex")

# ---------------------------------------------------------------- clones & inspired-by
F("Club de Nuit Intense Man", "Armaf", "$", "fruity:85,smoky:85,woody:70,citrus:60,musky:45,fresh:40",
  "lemon, pineapple, bergamot, black currant, apple", "birch, jasmine, rose", "musk, ambergris, patchouli, vanilla",
  "Sp Su F", "DN", "office,date,casual,club", 4, 5, inspired_by="creed-aventus",
  blurb="The legendary Aventus alternative — smokier and louder, at a fraction of the price.")
F("Club de Nuit Untold", "Armaf", "$", "amber:95,woody:75,sweet:65,warm spicy:50,floral:35,musky:40",
  "saffron, jasmine", "amberwood, ambergris", "fir resin, cedar",
  "F W Sp", "DN", "date,formal,club,casual", 5, 5, inspired_by="maison-francis-kurkdjian-baccarat-rouge-540",
  blurb="A very close Baccarat Rouge 540 alternative.", gender="unisex")
F("Club de Nuit Sillage", "Armaf", "$", "fresh:90,citrus:70,green:60,musky:65,fruity:45,woody:35",
  "bergamot, lemon, black currant", "green tea, ginger, violet", "musk, sandalwood, ambergris",
  "Sp Su", "D", "office,casual,gym", 4, 4, inspired_by="creed-silver-mountain-water",
  blurb="Silver Mountain Water's cold tea-and-citrus feel, with more punch.")
F("Club de Nuit Milestone", "Armaf", "$", "aquatic:85,citrus:70,fresh:70,fruity:50,woody:40,musky:40",
  "bergamot, sea notes, red fruits", "violet, sea salt", "sandalwood, musk, ambergris",
  "Sp Su", "D", "office,casual,outdoor", 4, 3, inspired_by="creed-millesime-imperial",
  blurb="Salty citrus in the Millésime Impérial style.", gender="unisex")
F("Club de Nuit Blue Iconic", "Armaf", "$", "citrus:85,woody:75,aromatic:60,fresh spicy:55,incense:40,amber:40",
  "grapefruit, lemon, mint, pink pepper", "ginger, jasmine, nutmeg", "incense, cedar, sandalwood, amber",
  "Sp Su F W", "DN", "office,formal,casual", 3, 3, inspired_by="chanel-bleu-de-chanel-edp",
  blurb="A budget take on Bleu de Chanel's citrus-incense woods.")
F("Tres Nuit", "Armaf", "$", "green:90,fresh:75,powdery:45,woody:50,aromatic:45",
  "lemon, green apple", "violet, iris, lemon verbena", "sandalwood, ambergris, musk",
  "Sp Su", "D", "office,casual", 3, 3, inspired_by="creed-green-irish-tweed",
  blurb="A long-loved Green Irish Tweed alternative.")
F("Khamrah", "Lattafa", "$", "warm spicy:85,sweet:90,vanilla:70,boozy:55,fruity:50,amber:50",
  "cinnamon, nutmeg, bergamot", "dates, praline, tuberose, mahonial", "vanilla, tonka bean, amberwood, myrrh, benzoin, akigalawood",
  "F W", "N", "date,casual,club", 5, 5, inspired_by="kilian-angels-share",
  blurb="Sweeter, date-and-praline take on Angels' Share — huge performance.", gender="unisex")
F("Asad", "Lattafa", "$", "warm spicy:85,amber:70,tobacco:50,fruity:45,woody:55,sweet:45",
  "black pepper, pineapple, tobacco", "coffee, iris, patchouli", "amber, dry wood, benzoin, labdanum, vanilla",
  "F W", "N", "date,club,casual", 5, 4, inspired_by="dior-sauvage-elixir",
  blurb="Spicy-amber Sauvage Elixir alternative, a little sweeter.")
F("Bade'e Al Oud Oud for Glory", "Lattafa", "$", "oud:90,warm spicy:70,lavender:45,woody:65,earthy:45,musky:40",
  "saffron, nutmeg, lavender", "oud, patchouli", "musk, oud",
  "F W", "N", "formal,date,club", 5, 5, inspired_by="initio-oud-for-greatness",
  blurb="Oud for Greatness at a tiny price.", gender="unisex")
F("Fakhar Black", "Lattafa", "$", "aromatic:80,fruity:65,fresh spicy:55,amber:60,woody:55,sweet:45",
  "apple, ginger, bergamot", "sage, juniper, geranium", "amberwood, tonka bean, cedar, vetiver",
  "Sp F W", "DN", "office,date,casual", 4, 4, inspired_by="yves-saint-laurent-y-eau-de-parfum",
  blurb="A close YSL Y EDP alternative.")
F("9pm", "Afnan", "$", "sweet:90,vanilla:75,fruity:60,warm spicy:55,lavender:50,amber:50",
  "apple, cinnamon, wild lavender, bergamot", "orange blossom, lily of the valley", "vanilla, tonka bean, amber, patchouli",
  "F W", "N", "club,date,casual", 5, 5, inspired_by="jean-paul-gaultier-ultra-male",
  blurb="Ultra Male's sweet club vibe, often said to last even longer.")
F("Supremacy Silver", "Afnan", "$", "fruity:85,smoky:60,woody:65,citrus:60,musky:50,fresh:45",
  "black currant, bergamot, apple, pineapple", "birch, patchouli, jasmine", "musk, oakmoss, ambergris, vanilla",
  "Sp Su F", "DN", "office,casual,date", 4, 4, inspired_by="creed-aventus",
  blurb="A smoother, fruitier Aventus-style scent.")
F("L'Aventure", "Al Haramain", "$", "citrus:85,fruity:70,woody:60,smoky:40,fresh:55,musky:40",
  "lemon, bergamot, black currant", "pineapple, jasmine, patchouli", "musk, ambergris, woody notes",
  "Sp Su", "D", "office,casual,gym", 4, 4, inspired_by="creed-aventus",
  blurb="Lemony, brighter spin on the Aventus style.")
F("Amber Oud Gold Edition", "Al Haramain", "$$", "fruity:90,sweet:75,citrus:60,musky:60,vanilla:55,amber:50",
  "bergamot, green notes", "melon, pineapple", "amber, vanilla, musk, woody notes",
  "Sp Su F", "DN", "casual,club,date", 5, 5, inspired_by="xerjoff-erba-pura",
  blurb="A popular Erba Pura alternative — big fruity sweetness.", gender="unisex")
F("Philos Pura", "Maison Alhambra", "$", "fruity:90,citrus:70,sweet:70,musky:60,vanilla:50,amber:40",
  "orange, lemon, bergamot", "fruits", "white musk, vanilla, amber",
  "Sp Su F", "DN", "casual,club,date", 4, 4, inspired_by="xerjoff-erba-pura",
  blurb="Budget Erba Pura alternative.", gender="unisex")
F("Kismet Angel", "Maison Alhambra", "$", "boozy:80,warm spicy:75,sweet:75,vanilla:60,gourmand:55,woody:40",
  "cognac, cinnamon", "tonka bean, oak", "praline, vanilla, sandalwood",
  "F W", "N", "date,casual", 4, 4, inspired_by="kilian-angels-share",
  blurb="Angels' Share alternative, closer to the original than Khamrah.", gender="unisex")
F("Tobacco Touch", "Maison Alhambra", "$", "tobacco:90,vanilla:80,warm spicy:65,sweet:60,fruity:35,woody:35",
  "tobacco leaf, spices", "vanilla, cacao, tonka bean", "dried fruits, woody notes",
  "F W", "N", "date,casual", 4, 3, inspired_by="tom-ford-tobacco-vanille",
  blurb="Tobacco Vanille alternative for a fraction of the price.", gender="unisex")
F("Salvo", "Maison Alhambra", "$", "fresh spicy:90,aromatic:70,citrus:60,amber:55,woody:45,lavender:35",
  "bergamot, pepper", "lavender, Sichuan pepper, geranium", "ambroxan, cedar, labdanum",
  "Sp Su F", "DN", "office,casual,gym", 3, 3, inspired_by="dior-sauvage",
  blurb="Inexpensive Sauvage alternative.")
F("Woody Oud", "Maison Alhambra", "$", "woody:90,oud:70,warm spicy:50,amber:40,smoky:35",
  "rosewood, cardamom, pepper", "oud, sandalwood, vetiver", "tonka bean, amber",
  "F W Sp", "DN", "office,date", 3, 3, inspired_by="tom-ford-oud-wood",
  blurb="Oud Wood-style smooth woods for very little.", gender="unisex")
F("Jean Lowe Ombre", "Maison Alhambra", "$", "leather:90,woody:45,earthy:40,warm spicy:35,animalic:35",
  "cardamom", "leather, jasmine", "amber, moss, patchouli",
  "F W Sp", "DN", "casual,date", 4, 4, inspired_by="tom-ford-ombre-leather",
  blurb="Ombré Leather alternative.", gender="unisex")
F("Barakkat Rouge 540", "Fragrance World", "$", "amber:90,woody:70,sweet:65,warm spicy:45,floral:35",
  "saffron, jasmine", "amberwood, ambergris", "fir resin, cedar",
  "F W Sp", "DN", "date,casual,club", 4, 4, inspired_by="maison-francis-kurkdjian-baccarat-rouge-540",
  blurb="Another well-known BR540 alternative.", gender="unisex")
F("Ambery Saffron", "Dossier", "$", "amber:90,woody:70,sweet:60,warm spicy:45",
  "saffron, jasmine", "amberwood, ambergris", "cedar, fir resin",
  "F W Sp", "DN", "casual,date", 3, 3, inspired_by="maison-francis-kurkdjian-baccarat-rouge-540",
  blurb="Dossier's BR540-inspired scent — easy to order online.", gender="unisex")
F("Woody Sandalwood", "Dossier", "$", "woody:90,leather:50,powdery:40,warm spicy:40,earthy:35",
  "cardamom, violet", "iris, papyrus", "sandalwood, cedar, leather",
  "Sp F W", "D", "office,casual", 3, 3, inspired_by="le-labo-santal-33",
  blurb="Dossier's Santal 33-inspired scent.", gender="unisex")

out = os.path.join(os.path.dirname(__file__), "..", "data", "fragrances.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
ids = {r["id"] for r in ROWS}
for r in ROWS:
    assert r["inspired_by"] in (None, *ids), (r["id"], r["inspired_by"])
assert len(ids) == len(ROWS), "duplicate ids"
with open(out, "w", encoding="utf-8") as f:
    json.dump({"version": 1, "fragrances": ROWS}, f, ensure_ascii=False, indent=1)
print(f"{len(ROWS)} fragrances, {sum(1 for r in ROWS if r['inspired_by'])} clone links -> {os.path.normpath(out)}")

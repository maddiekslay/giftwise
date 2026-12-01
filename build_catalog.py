"""Builds gifts.csv, the knowledge base the gift finder searches.
Each row is a generic gift idea (not a specific branded listing) with a typical price range.
Edit/add rows here, then run: python build_catalog.py
"""
import csv

# (name, description, tags, recipients, gift_type, price_low, price_high)
# recipients: any / adult / teen / kid / senior / partner / parent / coworker / friend
# gift_type: practical / experience / sentimental / fun / luxury / consumable
G = [
# Outdoors & fishing
("Fly-tying starter kit", "Vise, tools, and materials to tie custom flies at home in the off-season.", "fly fishing, fishing, crafts, outdoors, hands-on, hobby, retirement", "adult, senior, parent", "practical", 40, 90),
("Guided fly fishing trip", "Half-day guided trip on a new river with a local outfitter.", "fly fishing, fishing, outdoors, adventure, travel", "adult, parent, partner", "experience", 150, 400),
("Custom engraved fishing lure display box", "Shadow box to show off favorite lures or flies, engraved with a name or date.", "fishing, fly fishing, home decor, personalized, retirement", "adult, senior, parent", "sentimental", 35, 80),
("River map art print of their favorite fishing spot", "Minimalist print of a specific river or lake they love.", "fishing, outdoors, maps, home decor, personalized, art", "adult, senior, parent, friend", "sentimental", 30, 90),
("Waterproof fishing log journal", "Rite-in-the-rain journal to record catches, flies used, and conditions.", "fishing, fly fishing, journaling, outdoors", "adult, senior, parent", "practical", 15, 30),
("Hiking daypack", "Lightweight 20L pack with hydration sleeve for day hikes.", "hiking, outdoors, fitness, travel", "adult, teen, friend, partner", "practical", 50, 130),
("National Parks annual pass", "Year of entry to US national parks and federal recreation lands.", "hiking, outdoors, travel, camping, nature, adventure, retirement", "adult, senior, parent, partner", "experience", 80, 80),
("Camping hammock with straps", "Packable nylon hammock that sets up between two trees in minutes.", "camping, hiking, outdoors, relaxing", "adult, teen, friend", "fun", 25, 70),
("Portable camp coffee kit", "Hand grinder, pour-over cone, and insulated mug for coffee at the campsite.", "camping, coffee, outdoors, hiking", "adult, friend, partner", "practical", 40, 100),
("Bird feeder camera", "Smart feeder that photographs and identifies visiting birds.", "birdwatching, nature, technology, gardening, retirement", "senior, parent, adult", "fun", 120, 250),
("Binoculars for birdwatching", "8x42 binoculars, light enough to carry on walks.", "birdwatching, nature, hiking, outdoors, retirement", "senior, parent, adult", "practical", 80, 250),
("Stargazing telescope (beginner)", "Tabletop reflector telescope for moon and planet viewing.", "astronomy, science, nature, learning", "adult, teen, kid, senior", "fun", 90, 250),
# Cooking & food
("Cast iron Dutch oven", "Enameled cast iron pot for braises, bread, and soups.", "cooking, baking, kitchen, home", "adult, parent, partner, friend", "practical", 60, 350),
("Homemade pasta making class", "Hands-on class making fresh pasta from scratch.", "cooking, food, italian, learning, date night", "adult, partner, friend", "experience", 70, 150),
("Hot sauce making kit", "Peppers, vinegars, and bottles to make custom hot sauces.", "cooking, spicy food, diy, food", "adult, friend, coworker", "fun", 25, 50),
("Monthly coffee subscription", "Freshly roasted single-origin beans delivered for 3 months.", "coffee, food, consumable", "adult, coworker, friend, parent", "consumable", 45, 120),
("Gourmet olive oil tasting set", "Small bottles of olive oils and vinegars from different regions.", "cooking, food, foodie, entertaining", "adult, parent, coworker", "consumable", 30, 70),
("Personalized cutting board", "Engraved hardwood board with a family name or recipe.", "cooking, kitchen, personalized, home, wedding", "adult, parent, partner", "sentimental", 35, 90),
("Handwritten family recipe tea towel", "Tea towel printed with a loved one's handwritten recipe.", "cooking, family, personalized, memorial, baking", "parent, senior, adult", "sentimental", 25, 45),
("Sourdough starter kit", "Live starter, banneton basket, and lame for bread baking.", "baking, cooking, bread, hobby, diy", "adult, friend, parent", "practical", 30, 70),
("Instant-read meat thermometer", "Fast digital thermometer for grilling and roasting.", "grilling, cooking, bbq, kitchen", "adult, parent, coworker", "practical", 20, 100),
("Smoker wood chip sampler", "Hickory, apple, cherry, and mesquite chips for the grill.", "grilling, bbq, smoking meat, cooking", "adult, parent, friend", "consumable", 20, 40),
("Cookbook from their favorite cuisine", "Highly rated cookbook focused on a cuisine they love.", "cooking, books, food, travel, culture", "adult, friend, parent", "practical", 20, 45),
("Spice blend gift set", "Collection of global spice blends with recipe cards.", "cooking, food, spicy food, kitchen", "adult, coworker, friend", "consumable", 25, 60),
# Drinks
("Whiskey tasting set with glasses", "Two tasting glasses, stones, and a tasting journal.", "whiskey, bourbon, drinks, entertaining", "adult, parent, partner", "fun", 30, 80),
("Local brewery or winery tour", "Guided tour with tastings at a nearby brewery or vineyard.", "beer, wine, drinks, date night, local", "adult, partner, friend", "experience", 30, 120),
("Home cocktail kit", "Shaker, jigger, strainer, and recipe cards for classic cocktails.", "cocktails, drinks, entertaining, hosting", "adult, friend, partner", "practical", 30, 80),
("Wine aerator and preserver set", "Aerating pourer plus vacuum stoppers to keep wine fresh.", "wine, drinks, entertaining", "adult, parent, coworker", "practical", 20, 50),
("Loose-leaf tea sampler", "Assortment of green, black, oolong, and herbal teas.", "tea, relaxing, consumable, self-care", "adult, senior, coworker, friend", "consumable", 20, 50),
("Non-alcoholic craft spirits set", "Zero-proof spirits and mixers for alcohol-free cocktails.", "sober, health, drinks, entertaining, wellness", "adult, friend", "consumable", 35, 80),
# Tech
("Noise-cancelling wireless earbuds", "Compact earbuds with active noise cancellation.", "music, technology, travel, commuting, work from home, fitness", "adult, teen, partner", "practical", 80, 280),
("Smart tracker tags", "Bluetooth trackers for keys, wallets, and luggage.", "technology, travel, organization, forgetful", "adult, senior, parent, coworker", "practical", 25, 100),
("Digital photo frame (Wi-Fi)", "Frame family can send photos to from their phones.", "family, photos, technology, grandparents, long distance", "senior, parent", "sentimental", 80, 200),
("E-reader", "Glare-free e-ink reader that holds thousands of books.", "reading, books, travel, technology", "adult, senior, teen, parent", "practical", 100, 250),
("Portable power bank", "High-capacity charger for phones and tablets on the go.", "technology, travel, commuting, phones", "adult, teen, coworker", "practical", 25, 70),
("Mechanical keyboard", "Tactile mechanical keyboard for typing or gaming.", "technology, gaming, computers, work from home, programming", "adult, teen", "practical", 60, 200),
("Instant print camera", "Camera that prints small photos on the spot.", "photography, parties, memories, fun, art", "teen, adult, friend", "fun", 60, 150),
("Smart garden indoor herb kit", "Self-watering indoor garden with grow light.", "gardening, cooking, plants, apartment, technology", "adult, parent, friend", "practical", 80, 200),
("Retro handheld game console", "Handheld preloaded with classic-style games.", "gaming, nostalgia, retro, video games", "adult, teen, friend", "fun", 50, 120),
# Books, learning
("Book subscription box", "Curated book in their favorite genre each month.", "reading, books, mystery, fiction, romance", "adult, friend, teen", "consumable", 20, 60),
("Online masterclass subscription", "A year of video classes from experts in many fields.", "learning, creativity, cooking, writing, self-improvement", "adult, teen", "experience", 120, 180),
("Language learning course", "Premium subscription for a language they want to learn.", "learning, languages, travel, self-improvement", "adult, teen, senior", "experience", 60, 150),
("Personalized storybook for kids", "Picture book where the child is the main character.", "reading, personalized, kids, books", "kid", "sentimental", 30, 50),
("Book embosser with their name", "Embosser that marks 'From the library of...' on book pages.", "reading, books, personalized, library", "adult, senior, teen", "sentimental", 30, 60),
("Puzzle book and pen set", "Crosswords, logic puzzles, and a nice pen.", "puzzles, brain games, crosswords, retirement", "senior, adult, parent", "fun", 15, 35),
# Games & hobbies
("1000-piece jigsaw puzzle (art print)", "Puzzle featuring a famous painting or scenic photo.", "puzzles, art, relaxing, family, retirement", "adult, senior, parent", "fun", 20, 40),
("Cooperative board game", "Team-based strategy game for 2-4 players.", "board games, family, game night, strategy", "adult, teen, friend, partner", "fun", 25, 60),
("Party card game", "Fast, laugh-out-loud card game for groups.", "games, parties, friends, game night", "teen, adult, friend, coworker", "fun", 15, 30),
("Learn-to-paint watercolor kit", "Paints, brushes, paper, and a beginner guide.", "painting, art, creativity, crafts, relaxing, retirement", "adult, teen, senior", "practical", 30, 70),
("Pottery wheel class", "One-night or multi-week intro to wheel throwing.", "pottery, art, crafts, creativity, date night", "adult, partner, friend", "experience", 60, 250),
("Knitting starter kit", "Yarn, needles, and patterns for a first scarf or hat.", "knitting, crafts, diy, relaxing", "adult, teen, senior", "practical", 25, 60),
("Model ship or plane kit", "Detailed scale model to build and display.", "model building, crafts, history, hands-on, retirement", "adult, senior, teen", "fun", 30, 120),
("Lego set for adults", "Display-worthy building set (architecture, botanicals, etc.).", "lego, building, hands-on, design, relaxing", "adult, teen, partner", "fun", 40, 200),
("Chess set (wood) with clock", "Weighted wooden chess set plus a game clock.", "chess, strategy, board games, learning", "adult, teen, senior", "fun", 50, 150),
("Embroidery kit", "Pre-printed hoop pattern with threads and needles.", "embroidery, crafts, relaxing, diy", "adult, teen", "practical", 20, 40),
("Calligraphy starter set", "Pens, ink, and practice pads for hand lettering.", "calligraphy, art, writing, crafts, journaling", "adult, teen", "practical", 20, 50),
# Music
("Vinyl record of their favorite album", "A new pressing of an album that means something to them.", "music, vinyl, records, nostalgia", "adult, partner, friend, parent", "sentimental", 25, 50),
("Bluetooth record player", "Turntable with built-in speakers and Bluetooth out.", "music, vinyl, records, retro, home", "adult, teen, partner", "fun", 60, 200),
("Concert or show tickets", "Tickets to see a favorite artist, band, or musical.", "music, concerts, theater, date night, nights out", "adult, teen, partner, friend", "experience", 50, 300),
("Ukulele beginner bundle", "Ukulele, tuner, and online lessons.", "music, learning, instruments, hobby", "teen, adult, kid", "fun", 50, 120),
("Custom song lyric print", "Print of the lyrics to 'their song' with names and date.", "music, love, anniversary, personalized, home decor", "partner", "sentimental", 30, 80),
# Fitness & wellness
("Yoga mat and block set", "Non-slip mat with blocks and strap.", "yoga, fitness, wellness, self-care, stretching", "adult, teen, friend", "practical", 40, 120),
("Massage gun", "Percussive massager for sore muscles.", "fitness, running, recovery, gym, self-care", "adult, parent, partner", "practical", 60, 200),
("Spa day gift card", "Massage or facial at a local spa.", "self-care, relaxing, pampering, wellness, new mom", "adult, parent, partner, friend", "experience", 80, 250),
("Weighted blanket", "Calming blanket for better sleep and relaxing.", "sleep, relaxing, self-care, home, stress", "adult, teen, partner", "practical", 50, 150),
("Running belt and reflective gear", "Phone belt plus reflective vest and clip lights.", "running, fitness, safety, outdoors", "adult, teen", "practical", 25, 60),
("Smart water bottle", "Bottle that tracks intake and glows reminders.", "fitness, health, hydration, technology, work", "adult, coworker", "practical", 40, 80),
("Fitness class pack", "Pack of classes at a local cycling, barre, or climbing studio.", "fitness, gym, climbing, cycling, experience", "adult, friend, partner", "experience", 60, 200),
("Aromatherapy diffuser with oils", "Ultrasonic diffuser and essential oil sampler.", "relaxing, self-care, home, sleep, wellness", "adult, coworker, friend, parent", "practical", 25, 60),
("Meditation app annual subscription", "A year of guided meditation and sleep stories.", "meditation, mental health, sleep, wellness, stress", "adult, teen", "experience", 50, 70),
("Golf lesson package", "Lessons with a local golf pro.", "golf, sports, learning, retirement", "adult, parent, senior", "experience", 100, 300),
("Personalized golf balls", "A dozen premium golf balls printed with initials.", "golf, sports, personalized, fathers day, retirement", "adult, parent, senior, coworker", "fun", 30, 60),
("Pickleball paddle set", "Two paddles, balls, and a carry bag.", "pickleball, sports, fitness, retirement, social", "adult, senior, parent, friend", "fun", 40, 120),
# Home & personal
("Plush robe and slippers", "Cozy matching robe and slipper set.", "relaxing, self-care, home, cozy, pampering", "adult, parent, partner, senior", "practical", 40, 120),
("Scented candle set", "Trio of soy candles in seasonal scents.", "home, relaxing, cozy, decor", "adult, coworker, friend, parent", "consumable", 20, 60),
("Houseplant with ceramic pot", "Easy-care plant like a pothos or snake plant.", "plants, gardening, home decor, apartment, new home", "adult, coworker, friend", "practical", 25, 70),
("Custom star map print", "Map of the night sky from a special date and place.", "personalized, anniversary, love, astronomy, home decor, birth", "partner, parent, friend", "sentimental", 35, 90),
("Custom pet portrait", "Illustrated or painted portrait of their pet.", "pets, dogs, cats, art, personalized, home decor", "adult, friend, partner, parent", "sentimental", 40, 150),
("Dog adventure kit", "Hands-free leash, collapsible bowl, and treat pouch.", "pets, dogs, hiking, outdoors", "adult, friend", "practical", 30, 70),
("Cat window perch and toy set", "Suction window bed plus interactive toys.", "pets, cats, home", "adult, friend", "fun", 25, 60),
("Leather weekender bag", "Carry-on size duffel for weekend trips.", "travel, fashion, style, luxury", "adult, partner, parent", "luxury", 120, 400),
("Travel organizer set", "Packing cubes, toiletry bag, and passport wallet.", "travel, organization, adventure", "adult, teen, partner, friend", "practical", 30, 80),
("Scratch-off travel map", "World map to scratch off places they've visited.", "travel, adventure, maps, home decor", "adult, teen, partner, friend", "fun", 20, 40),
("Engraved watch", "Classic watch engraved with a date or message.", "fashion, style, personalized, milestone, graduation, retirement", "adult, partner, parent", "luxury", 120, 500),
("Birthstone necklace", "Dainty pendant with their birthstone.", "jewelry, fashion, personalized, birthday", "partner, parent, friend, teen", "sentimental", 40, 200),
("Cashmere scarf", "Soft, warm scarf in a classic neutral color.", "fashion, style, cozy, winter, luxury", "adult, parent, partner", "luxury", 80, 200),
("Monogrammed leather wallet", "Slim wallet with embossed initials.", "fashion, personalized, everyday carry, graduation", "adult, partner, parent", "practical", 40, 120),
("Desk organizer (wood)", "Wooden organizer with phone stand and pen holders.", "work, office, organization, work from home", "adult, coworker", "practical", 25, 60),
("Insulated travel mug", "Leak-proof mug that keeps drinks hot for hours.", "coffee, tea, commuting, work, travel", "adult, coworker, teen", "practical", 20, 45),
("Nice pen and notebook set", "Quality pen paired with a hardcover dotted notebook.", "writing, journaling, work, office, planning", "adult, coworker, teen", "practical", 25, 70),
("Guided journal", "Prompted journal for gratitude, reflection, or memories.", "journaling, writing, self-care, mental health, reflection", "adult, teen, friend", "practical", 15, 35),
# Sentimental / family
("Grandparent memory journal", "Prompted book for grandparents to write their life stories.", "family, memories, grandparents, storytelling, legacy", "senior, parent", "sentimental", 20, 40),
("Recorded life story interview service", "Weekly email prompts turned into a printed memoir book.", "family, memories, storytelling, legacy, grandparents, retirement", "senior, parent", "sentimental", 80, 120),
("Custom photo book", "Printed album of shared photos and memories.", "photos, memories, family, love, anniversary, friendship", "partner, parent, friend, senior", "sentimental", 30, 100),
("Framed family tree print", "Illustrated family tree with names.", "family, history, genealogy, personalized, home decor", "senior, parent", "sentimental", 40, 120),
("DNA ancestry test kit", "Saliva test that reveals ancestry and relatives.", "genealogy, family, history, science", "adult, senior, parent", "fun", 60, 120),
("Open-when letters bundle", "Set of sealed letters to open at certain moments.", "love, long distance, friendship, personalized, diy", "partner, friend", "sentimental", 10, 30),
("Date night jar or card deck", "Deck of date ideas to draw from all year.", "date night, love, couples, anniversary, fun", "partner", "fun", 15, 35),
("Couples cooking class", "Evening class cooking a full meal together.", "date night, cooking, couples, anniversary, food", "partner", "experience", 100, 250),
("Hot air balloon ride", "Sunrise balloon flight with a celebration toast.", "adventure, bucket list, anniversary, milestone, experience", "partner, parent, adult", "experience", 200, 400),
("Weekend getaway gift card", "Gift card toward a cabin or B&B stay.", "travel, relaxing, couples, adventure, nature", "partner, parent", "experience", 150, 500),
# Kids & teens
("STEM robot building kit", "Build-and-code robot for beginners.", "science, robots, coding, stem, building, technology", "kid, teen", "fun", 40, 120),
("Art supply caddy", "Markers, colored pencils, sketchbooks in a carry case.", "art, drawing, creativity, crafts", "kid, teen", "fun", 25, 60),
("Kids science experiment kit", "Safe chemistry and slime experiments with guide.", "science, stem, experiments, learning", "kid", "fun", 25, 50),
("Kids camping tent (indoor/outdoor)", "Pop-up play tent for backyard or living room.", "outdoors, camping, imagination, play", "kid", "fun", 30, 70),
("Scooter or balance bike", "Starter ride for active younger kids.", "outdoors, active, sports, play", "kid", "fun", 40, 120),
("Magnetic tiles set", "Open-ended building tiles for creative play.", "building, stem, creativity, play", "kid", "fun", 40, 100),
("Room LED light strip", "App-controlled color lights for a bedroom.", "room decor, technology, aesthetic, gaming", "teen", "fun", 20, 50),
("Teen skincare starter set", "Gentle cleanser, moisturizer, and SPF.", "skincare, self-care, beauty", "teen", "consumable", 25, 60),
("Driving lessons package", "Lessons with a certified driving instructor.", "driving, learning, milestone, independence", "teen", "experience", 150, 400),
# Workplace / coworker / small budget
("Gourmet chocolate bar sampler", "Assorted bars from craft chocolate makers.", "chocolate, sweets, food, consumable", "coworker, friend, adult, any", "consumable", 15, 40),
("Desk succulent trio", "Three low-maintenance succulents in mini pots.", "plants, office, desk, decor", "coworker, friend", "practical", 15, 35),
("Funny coffee mug", "Witty mug matched to their job or inside joke.", "coffee, humor, office, work", "coworker, friend", "fun", 12, 25),
("Phone stand and cable organizer", "Clean desk setup accessories.", "technology, office, organization, work from home", "coworker, adult", "practical", 15, 35),
("Lip balm and hand cream set", "Small luxury set for dry winter skin.", "self-care, winter, beauty, consumable", "coworker, friend, any", "consumable", 12, 30),
("Gift card to a local coffee shop", "Gift card to a neighborhood café.", "coffee, local, consumable, work", "coworker, friend, teen, any", "consumable", 10, 50),
("Cozy socks bundle", "Three pairs of soft, patterned socks.", "cozy, winter, home, humor", "any, coworker, friend, teen", "practical", 15, 30),
("Mini puzzle game (brain teaser)", "Metal or wooden puzzle to solve at the desk.", "puzzles, brain games, office, fun", "coworker, teen, adult", "fun", 10, 25),
# Milestones
("Retirement bucket list journal", "Journal for planning adventures and goals in retirement.", "retirement, travel, planning, journaling, milestone", "senior, parent, adult", "sentimental", 15, 35),
("Graduation keepsake box", "Engraved box for diplomas, photos, and mementos.", "graduation, milestone, memories, personalized", "teen, adult", "sentimental", 30, 80),
("New home address sign", "Custom house-number or family name sign.", "new home, home decor, personalized, housewarming", "adult, parent, friend", "sentimental", 40, 120),
("New parent meal delivery credit", "Credit for ready-made meals during the newborn weeks.", "new baby, new parents, food, practical help", "adult, friend, parent", "consumable", 50, 150),
("Baby milestone blanket", "Blanket with months marked for monthly photos.", "new baby, photos, memories, baby shower", "parent, adult", "sentimental", 30, 60),
("Sympathy care package", "Tea, candle, and a comforting book.", "sympathy, grief, comfort, self-care", "any, adult, friend, coworker", "sentimental", 30, 70),
("Get-well comfort kit", "Soft blanket, puzzle book, tea, and lip balm.", "get well, recovery, comfort, hospital", "any, adult, senior, friend", "practical", 30, 70),
]

with open("gifts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "name", "description", "tags", "recipients", "gift_type", "price_low", "price_high"])
    for i, row in enumerate(G, start=1):
        w.writerow([f"G{i:03d}", *row])
print(f"Wrote {len(G)} gifts to gifts.csv")

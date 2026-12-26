"""Cosmetic room finds only. Keys are save identifiers, not inventory item IDs."""

from dataclasses import dataclass
from hashlib import blake2s
import re


@dataclass(frozen=True)
class Entry:
    key: str
    label: str
    kind: str
    depth: int
    color: str
    pattern: int
    cost: int


_COLORS = ("red", "teal", "ochre", "blue", "white", "olive", "rust", "mint")
_BASE_COST = {
    "print": 3, "bedding": 3, "hat": 1, "coat": 4,
    "sweater": 2, "lamp": 3, "lights": 2, "curio": 1,
}

# Each pair of rows is one finish, in _COLORS order: everyday, then deep find.
# Each column is a design family. Titles are authored, never random adjective pairs.
_DESIGNS = {
    # Floor studies, views, old advertisements, impossible scenes.
    "print": (
        "Fire Door Study|Last Ferry Home|Theater Tonight|The Exit Blinks First",
        "Red Wing Evacuation|Sunset Under Concrete|Velvet Matinee|A Door Left Breathing",
        "Tiled Changing Room|Reservoir at Dusk|Swim All Winter|The Dry End of the Pool",
        "Sump Gallery Elevation|Sea Beyond the Lift|Vacancy at the Baths|Tide Above the Ceiling",
        "Waiting Room in Yellow|Wheat Past Reception|Visit Sunny Acres|An Extra Afternoon",
        "Wallpaper Cross Section|Carpet to the Horizon|Tomorrow at Half Price|The Sun Has a Pull Cord",
        "Night Shift Stairwell|Rain Across the Lot|Ride the Overnight|Blue Hour Lasts Forever",
        "Freight Lift Interior|Ocean in Bay Three|The Last Sleeper Car|Two Moons in the Copier",
        "Survey of Empty Cubicles|Snow at the Tollbooth|New Homes This Spring|Your Chair Was Here",
        "White Passage Exposure|Blizzard Behind Glass|The Model Family|A Window Facing Inward",
        "Botanical Annex|Pines Past Dispatch|Join the Garden Club|A Tree in the Vent",
        "Blind Conservatory|Orchard Under Lamps|Grow Your Own Summer|Leaves on Both Sides",
        "Service Stair Landing|Sunrise at the Depot|Railway Lunch Special|Rust Falls Like Rain",
        "Boiler Hall Cutaway|Embers in the Canal|Steelworks Open Day|The Escalator Sheds",
        "Clinic After Hours|Dawn Over Exit Lane|Fresh Air Upstairs|Footprints in the Light",
        "Relay Choir Blueprint|Aurora on the Tiles|The Quietest Motel|Emergency Sky Test",
    ),
    # Pieced quilts, stripes/checks, printed cottons, tufted or piled covers.
    "bedding": (
        "Box Office Patch Quilt|Canteen Check Flannel|Red Poppy Percale|Ushers' Velvet Throw",
        "Marquee Star Quilt|December Tartan Duvet|Holly Berry Sateen|Last Show Chenille",
        "Pool Lane Quilt|Locker Stripe Linen|Tilefish Cotton Sheets|Deep End Fleece",
        "Floodgate Silk Quilt|Bathhouse Herringbone|Seahorse Muslin|Drowned Motel Velour",
        "Buttercup Block Quilt|Awning Stripe Ticking|Sunroom Daisy Cotton|Honeycomb Waffle Throw",
        "Threshold Diamond Quilt|Carpet Grid Flannel|Wallpaper Rose Duvet|Late Sun Corduroy",
        "Parcel Post Quilt|Porter Pinstripe Linen|Night Train Cotton|Storm Cloud Sherpa",
        "Lost Letters Quilt|Transit Map Plaid|Midnight Moth Sateen|Blue Static Mohair",
        "Laundry Scrap Quilt|Chalk Stripe Sheets|Milk Glass Floral Linen|Cloud Pile Blanket",
        "Snowblind Star Quilt|Frost Window Damask|White Orchid Percale|Polar Night Faux Fur",
        "Depot Canvas Quilt|Field Cot Plaid|Fern Print Sheets|Bunker Wool Blanket",
        "Moss Path Quilt|Forester Check Flannel|Atrium Ivy Duvet|Peat Bog Boucle",
        "Brickwork Patch Quilt|Railyard Stripe Cotton|Copper Leaf Linen|Boiler Room Felt",
        "Kiln Tile Quilt|Autumn Lodge Tartan|Ember Vine Sateen|Fireside Plush Throw",
        "Clinic Pinwheel Quilt|Candy Stripe Sheets|Spearmint Sprig Cotton|Coolroom Loop Terry",
        "Return Signal Quilt|Seafoam Grid Duvet|Ghost Fern Percale|Afterglow Angora",
    ),
    # Pom hats, close knits, peaked caps, broad brims.
    "hat": (
        "Break Room Santa Hat|Fire Watch Beanie|Parcel Rush Cap|Berry Felt Cloche",
        "Midnight Mall Santa Hat|Matinee Rib Knit|Red Curtain Bellhop Cap|Velvet Rope Fedora",
        "Pool Party Pom Hat|Filter Crew Watch Cap|Lifeguard Peak Cap|Storm Drain Sou'wester",
        "Deep Winter Santa Hat|Canal Lock Skullcap|Aquarium Tour Cap|Floodplain Bucket Hat",
        "Mustard Pom Beanie|Custodian Knit Cap|Lift Attendant Cap|Sun Deck Straw Hat",
        "Holiday Shift Bobble Hat|Honey Cable Beanie|Golden Usher Cap|Dandelion Boater",
        "Night Mail Pom Hat|Cold Dock Beanie|Dispatch Trucker Cap|Harbor Rain Hat",
        "Snow Day Ski Hat|Blue Hour Fisher Knit|Sleeper Car Cap|Moonlit Trilby",
        "Frosted Santa Hat|Laundry Rib Beanie|Bakery Paper Cap|White Canvas Bucket",
        "Snowfall Santa Hat|Freezer Watch Knit|First Snow Conductor Cap|Ivory Felt Homburg",
        "Pinecone Bobble Hat|Groundskeeper Beanie|Garden Center Cap|Trail Guide Bush Hat",
        "Tree Lot Santa Hat|Moss Stitch Toque|Orchard Patrol Cap|Conservatory Panama",
        "Copper Pom Hat|Foundry Wool Cap|Freight Clerk Cap|Brick Dust Bucket",
        "Chimney Sweep Bobble Hat|Ember Knit Toque|Steam Line Engineer Cap|Burnt Sienna Bowler",
        "Clinic Charity Pom Hat|Coolant Knit Cap|Soda Counter Visor|Mint Canvas Sun Hat",
        "Exit Glow Santa Hat|Glacier Cable Knit|Return Desk Cap|Sea Glass Pork Pie",
    ),
    # Rainwear, work coats, long tailored coats, insulated outerwear.
    "coat": (
        "Fire Lane Slicker|Ticket Punch Jacket|Theater Doorman Coat|Cherry Puffer",
        "Siren Rain Cape|Last Alarm Barn Coat|Santa's Velvet Coat|Winter Parade Parka",
        "Sump Crew Raincoat|Filter Change Chore Coat|Lagoon Motel Trench|Poolside Windbreaker",
        "Reservoir Storm Cape|Tide Gauge Jacket|Flood Ward Peacoat|Deep Freeze Anorak",
        "Crossing Guard Mac|Sorting Bay Jacket|Mustard Wool Topcoat|Loading Dock Puffer",
        "Yellow Hall Poncho|Sun Bleached Duster|Hotel Detective Trench|Frost Line Parka",
        "Night Porter Raincoat|Switchboard Shop Coat|Blue Platform Peacoat|Cold Store Bomber",
        "Hard Rain Oilskin|Last Train Work Jacket|Blue Velvet Overcoat|Midnight Down Parka",
        "Frosted Vinyl Mac|Clinic Lab Coat|Ivory Lobby Topcoat|Ice Box Jacket",
        "Phantom Rain Cape|Darkroom Dust Coat|Snowbound Opera Coat|Whiteout Expedition Parka",
        "Garden Hose Slicker|Greenhouse Chore Coat|Field Office Trench|Pine Needle Bomber",
        "Reed Bed Poncho|Caretaker Wax Jacket|Orchard Keeper Ulster|Tree Line Parka",
        "Rustwater Raincoat|Welding Bay Jacket|Clay Brown Overcoat|Furnace Shift Puffer",
        "Oxide Storm Cape|Brassworks Duster|Copper Button Peacoat|Chimney Down Jacket",
        "Sprinkler Test Mac|Pharmacy Shop Coat|Seafoam Dress Coat|Chiller Crew Jacket",
        "Exit Sign Poncho|Clean Room Smock|Verdigris Velvet Coat|Ice Fog Parka",
    ),
    # Rib knits, bands, pictorial knits, heavier cable and holiday designs.
    "sweater": (
        "Ticket Seller Rib Knit|Fire Drill Stripe Sweater|Cherry Soda Pullover|Hearth Cable Sweater",
        "Velvet Seat Cardigan|Candy Cane Crewneck|Santa Sleigh Sweater|Last Christmas Knit",
        "Tile Room Crewneck|Pool Lane Stripe Knit|Bath Duck Pullover|Whirlpool Cable Knit",
        "Deep Water Rollneck|Tide Mark Cardigan|Sunken Key Sweater|Sea Ice Fair Isle",
        "Custodian Rib Sweater|Warning Band Crewneck|Daisy Clock Pullover|Lamp Cord Cable Knit",
        "Harvest Mock Neck|Awning Stripe Cardigan|Lost Sun Sweater|Honey Star Aran",
        "Night Desk V-Neck|Mail Route Raglan|Blue Train Pullover|Harbor Rope Sweater",
        "Dusk Shift Turtleneck|Elevator Band Knit|Moon Phase Sweater|Solstice Snowflake Knit",
        "Laundry Cotton Sweater|Chalk Line Cardigan|Polar Bear Crewneck|Vanilla Cable Knit",
        "White Noise Rollneck|Frost Band Pullover|Blank Screen Sweater|Paper Snow Fair Isle",
        "Cot Room Crewneck|Park Staff Stripe Knit|Pine Tree Pullover|Fern Cable Sweater",
        "Lichen Wool Cardigan|Moss Band V-Neck|Indoor Forest Knit|Hidden Deer Sweater",
        "Kiln Shift Pullover|Depot Band Sweater|Fox in Transit Knit|Foundry Cable Knit",
        "Cider Rib Cardigan|Autumn Track Raglan|Copper Owl Sweater|Fireside Fair Isle",
        "Clinic Cotton Crewneck|Soda Stripe Pullover|Exit Arrow Sweater|Seafoam Cable Knit",
        "Frost Glass Cardigan|Signal Band Sweater|Glowworm Pullover|Winter Lights Sweater",
    ),
    # Task lamps, shades, portable lanterns, sculptural or novelty lights.
    "lamp": (
        "Dispatch Clamp Lamp|Velvet Lobby Shade|Red Glass Camp Lantern|On Air Desk Lamp",
        "Darkroom Swing Lamp|Last Booth Silk Lamp|Night Watch Beacon|Matinee Heart Lamp",
        "Pool Office Task Lamp|Ripple Glass Table Lamp|Flood Crew Hand Lamp|Bubble Column Lamp",
        "Banker's Lagoon Lamp|Deep End Pleated Shade|Diver's Cage Lantern|Jellyfish Night Lamp",
        "Drafting Room Lamp|Amber Fringe Lamp|Depot Storm Lantern|Plastic Sun Lamp",
        "Archive Reading Lamp|Honeycomb Pendant|Lost Mine Lantern|Perpetual Noon Globe",
        "Sorting Desk Lamp|Denim Drum Shade|Rail Guard Lantern|Blue TV Night Light",
        "Blue Shift Angle Lamp|Midnight Tassel Lamp|Signal Box Lantern|Artificial Moon Lamp",
        "Clinic Exam Lamp|Linen Bedside Shade|Frosted Milk Lantern|Porcelain Rabbit Lamp",
        "Copy Stand Gooseneck|White Feather Lamp|Polar Survey Lantern|Snow Globe Night Light",
        "Repair Bench Lamp|Fern Print Table Lamp|Canvas Camp Lantern|Greenhouse Bud Lamp",
        "Map Room Swing Lamp|Atrium Leaf Shade|Forest Watch Lantern|Moss Garden Glow Jar",
        "Tool Crib Clamp Lamp|Clay Base Reading Lamp|Oxide Wire Lantern|Boiler Gauge Light",
        "Switchyard Pivot Lamp|Cinder Silk Shade|Kiln Keeper Lantern|Clockwork Eclipse Lamp",
        "Pharmacy Counter Lamp|Mint Glass Lamp|Tunnel Guide Lantern|Soda Fountain Lamp",
        "Aftercare Reading Lamp|Opal Mist Shade|Return Route Beacon|Aurora Desk Globe",
    ),
    # Bulb strings, dangling drops, shaped holiday chains, luminous rope.
    "lights": (
        "Red Cinema Bulbs|Berry Drop Lights|Holiday Stocking Lights|Box Office Rope Lights",
        "Matinee Marquee Chain|Ruby Glass Icicles|Tiny Santa Hat Lights|Last Call Neon Cord",
        "Pool Deck Globes|Dripping Tap Lights|Seahorse Fairy Lights|Lido Rail Glow Rope",
        "Deep Pool Festoon|Lagoon Prism Drops|Glass Fish Garland|Waterline Tube Lights",
        "Lunchroom Bulb String|Amber Teardrop Lights|Paper Star Garland|Aisle Guide Rope",
        "Golden Ticket Festoon|Honey Glass Cascades|Solstice Bell Lights|Sunset Filament Rope",
        "Night Bus Bulb Chain|Blue Rain Lights|Holiday Whale Lights|Platform Edge Glow Cord",
        "Midnight Carnival Bulbs|Storm Window Icicles|Little Moon Garland|After Hours Neon Rope",
        "Cotton Ball Lights|Window Icicle Lights|Snowflake Fairy Lights|White Stair Rope Lights",
        "First Snow Festoon|Crystal Frost Cascade|Paper Angel Garland|Static Halo Cord",
        "Garden Path Bulbs|Dewdrop String Lights|Pinecone Holiday Lights|Green Exit Rope",
        "Orchard Lantern Chain|Rainforest Light Curtain|Tiny Fir Tree Garland|Ivy Wrapped Glow Cord",
        "Warehouse Cage Bulbs|Copper Drop Lights|Gingerbread House Lights|Heater Coil Rope",
        "Forge Yard Festoon|Emberfall Curtain|Clockwork Acorn Garland|Warm Wire Neon Rope",
        "Mint Patio Lights|Chiller Drip Lights|Candy Star Garland|Pharmacy Glow Cord",
        "Frosted Exit Festoon|Aurora Icicle Lights|Ghost Bulb Garland|Return Path Neon Rope",
    ),
    # Display-only keepsakes: desktop tools, tableware, trinkets, salvaged relics.
    "curio": (
        "Reception Stapler|Chipped Cherry Mug|Windup Fire Engine|Bent Alarm Bell",
        "Final Notice Stamp|Marquee Popcorn Tin|Red Velvet Music Box|Silent Call Button",
        "Pool Locker Padlock|Enamel Lunch Pail|Souvenir Glass Dolphin|Pump Room Valve Wheel",
        "Tide Table Compass|Deep End Tea Set|Sunken Hotel Key|Brass Pressure Dial",
        "Yellow Desk Timer|Honey Jar Coin Bank|Plastic Crane Figurine|Loose Lift Arrow",
        "Perpetual Page Calendar|Sunrise Tea Caddy|Ticket Window Bell|Golden Fuse Box Cover",
        "Night Shift Hole Punch|Railway Coffee Pot|Blue Toy Bus|Switchboard Receiver",
        "Clock That Runs Late|Star Map Biscuit Tin|Snow Globe of the Lot|Last Platform Sign",
        "Ceramic Pen Cup|Diner Sugar Shaker|White Porcelain Cat|Cracked Vent Grille",
        "Date Stamp for Tomorrow|Ivory Cake Stand|Empty Family Frame|Unmarked Intercom",
        "Field Glasses Case|Scout Mess Tin|Pressed Fern Paperweight|Surplus Meter Face",
        "Lost Property Ledger|Greenhouse Tea Urn|Moss Terrarium|Garden Lift Plaque",
        "Depot Tape Measure|Rust Glaze Teapot|Model Freight Car|Old Pipe Flange",
        "Sorting Office Scales|Copper Kettle|Clockwork Sparrow|Numberless Safe Dial",
        "Clinic Desk Fan|Seafoam Milk Jug|Glass Marble Pyramid|Broken Exit Lens",
        "Unlisted Extension Phone|Frosted Sundae Glass|Pocket Aquarium|Return Signal Relay",
    ),
}


def _catalog() -> dict[str, Entry]:
    catalog = {}
    for kind, rows in _DESIGNS.items():
        for row, designs in enumerate(rows):
            finish, deep = divmod(row, 2)
            for pattern, label in enumerate(designs.split("|")):
                # Keep each pattern and palette available early. The second
                # collection alternates tiers so no finish is always expensive.
                if kind == "print":
                    depth = 2 + deep
                elif deep:
                    depth = 2 + (finish + pattern) % 2
                else:
                    depth = 1
                cost = _BASE_COST[kind] + 2*(depth - 1) + pattern//2
                slug = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
                key = f"{kind}_{slug}"
                if key in catalog:
                    raise ValueError(f"Duplicate room key: {key}")
                catalog[key] = Entry(key, label, kind, depth, _COLORS[finish], pattern, cost)
    return catalog


CATALOG: dict[str, Entry] = _catalog()

# Common : uncommon : rare = 3 : 2 : 1 per design. Prints always have rare
# weight, even the first set that becomes available on the second floor.
_DROPS = {
    floor: tuple(
        key for key, item in sorted(CATALOG.items()) if item.depth <= floor
        for _ in range(1 if item.kind == "print" else 4 - item.depth)
    )
    for floor in (1, 2, 3)
}


def find(depth: int, token: str, cycle: int) -> str:
    """Roll one cosmetic key, stable across processes and independent of visit order."""
    if depth < 1:
        raise ValueError("Room finds start at depth 1")
    pool = _DROPS[min(depth, 3)]
    seed = f"{depth}:{cycle}:{token}".encode("utf-8")
    roll = int.from_bytes(blake2s(seed, digest_size=8).digest(), "big")
    return pool[roll % len(pool)]

"""Draft query bank + concept-level relevance definitions (PROVISIONAL, awaiting owner review).

How relevance is established (and why it is not circular)
---------------------------------------------------------
The 279 catalog products were read in full by the author and each *concept* (e.g. "frozen tuna") was mapped by
hand to product codes with a grade 0-3. No retrieval algorithm, rank, score or allocated offer is used as
truth. Listing- and company-grain judgments are *derived deterministically* from the product-level concept
grades plus explicit structured constraints (market, unit, price, stock, MOQ, status, role) computed from the
canonical data with Decimal arithmetic. Every row is labelled ``provisional_generated`` until the owner approves.

Grades: 3 highly relevant (the thing asked for), 2 relevant (clearly within the request), 1 marginal
(related / substitute / neighbouring product), 0 irrelevant (explicit hard negatives are written out).
"""
from __future__ import annotations

# ----------------------------------------------------------------------------- concepts
# concept_id: (family, label, {product_code: grade}, [hard-negative product codes])
CONCEPTS: dict[str, tuple[str, str, dict[str, int], list[str]]] = {
    # --- food & agriculture
    "tuna_frozen": ("fish_tuna", "frozen tuna", {"030342": 3, "030343": 3, "030349": 3, "051191": 1}, ["020230", "020721"]),
    "skipjack": ("fish_tuna", "skipjack and other frozen tuna", {"030343": 3, "030342": 2, "030349": 2}, ["020230"]),
    "code_030342": ("fish_tuna", "yellowfin tuna (code 030342)", {"030342": 3, "030343": 1, "030349": 1}, []),
    "beef_frozen": ("meat", "frozen beef", {"020230": 3, "160250": 1}, ["020329", "020721"]),
    "code_020230": ("meat", "frozen boneless beef (code 020230)", {"020230": 3, "160250": 1}, ["020329"]),
    "code_020329": ("meat", "frozen pork (code 020329)", {"020329": 3, "160100": 1}, ["020230"]),
    "poultry": ("meat", "frozen chicken", {"020721": 3, "160239": 2}, ["020230", "020329"]),
    "meat_beef_poultry": ("meat", "frozen beef or chicken", {"020230": 3, "020721": 3}, ["020329"]),
    "sausages": ("meat", "sausages", {"160100": 3, "160239": 1, "160250": 1}, []),
    "milk": ("dairy", "milk", {"040120": 3}, ["040690"]),
    "dairy": ("dairy", "dairy products", {"040120": 3, "040690": 3}, []),
    "flowers": ("plants", "fresh cut flowers", {"060310": 3, "060299": 1}, []),
    "tomatoes": ("vegetables", "tomatoes", {"070200": 3, "071290": 1}, []),
    "chickpeas": ("vegetables", "chickpeas", {"071320": 3, "071022": 1}, []),
    "dates": ("fruit", "dates", {"080410": 3, "081340": 1}, []),
    "dried_fruit": ("fruit", "dried fruit", {"081340": 3, "080410": 2}, []),
    "melons": ("fruit", "melons", {"080710": 3}, []),
    "coffee": ("coffee", "coffee", {"090111": 3, "090121": 3}, ["090210"]),
    "roasted_coffee": ("coffee", "roasted coffee", {"090121": 3, "090111": 1}, ["090210"]),
    "code_090121": ("coffee", "roasted coffee (code 090121)", {"090121": 3, "090111": 1}, []),
    "tea": ("tea", "green tea", {"090210": 3}, ["090121"]),
    "spices": ("spices", "spices", {"091099": 3, "210390": 1, "330210": 1}, []),
    "maize": ("cereal", "maize", {"100590": 3, "100890": 1}, []),
    "flour": ("cereal", "cereal flour", {"110290": 3, "110311": 1}, []),
    "malt": ("cereal", "malt", {"110710": 3}, []),
    "sesame": ("seeds", "sesame seeds", {"120740": 3, "120991": 1}, []),
    "sowing_seed": ("seeds", "vegetable seeds for sowing", {"120991": 3}, ["120740"]),
    "licorice": ("plant_extracts", "liquorice extract", {"130212": 3, "130219": 1}, []),
    "olive_oil": ("oils", "olive oil", {"150990": 3, "151490": 1, "151590": 1}, ["340399", "270900"]),
    "veg_oil": ("oils", "vegetable oil", {"150990": 3, "151490": 3, "151590": 3}, ["270900", "340399"]),
    "name_151490": ("oils", "rapeseed oil (name lookup)", {"151490": 3, "150990": 1, "151590": 1}, []),
    "sugar": ("sugar_choc", "sugar", {"170199": 3, "170490": 1}, []),
    "chocolate": ("sugar_choc", "chocolate", {"180631": 3, "180632": 3, "180690": 2, "170490": 1}, ["190530"]),
    "pasta": ("bakery", "pasta", {"190230": 3}, []),
    "biscuits": ("bakery", "biscuits and wafers", {"190530": 3, "190590": 1}, []),
    "frozen_potatoes": ("vegetables", "frozen potatoes", {"200410": 3}, ["070200"]),
    "juice": ("beverages", "fruit juice", {"200990": 3, "220290": 1}, ["080410"]),
    "mineral_water": ("beverages", "mineral water", {"220210": 2, "220190": 1}, []),
    "soft_drinks": ("beverages", "soft drinks", {"220210": 3, "220290": 3, "200990": 1}, []),
    "pet_food": ("feed", "pet food for cats and dogs", {"230910": 3, "230990": 3, "230400": 1}, []),
    "tobacco": ("tobacco", "tobacco", {"240110": 3, "240310": 3, "240391": 3}, []),
    # --- minerals, energy, chemicals
    "granite": ("stone", "granite", {"251611": 3, "680293": 3}, []),
    "cement": ("cement", "portland cement", {"252329": 3}, ["680911"]),
    "name_cement": ("cement", "cement (name lookup)", {"252329": 3}, []),
    "ore": ("ores", "metal ores", {"260111": 3, "260300": 3}, []),
    "crude_oil": ("petroleum", "crude petroleum oil", {"270900": 3, "271000": 1}, ["150990", "340399"]),
    "alumina": ("chemicals_misc", "aluminium oxide", {"281820": 3}, []),
    "methanol": ("chemicals_misc", "methanol", {"290511": 3}, []),
    "vitamins": ("chemicals_misc", "vitamins", {"293629": 3}, []),
    "fertilizer": ("fertilizer", "fertilizer", {"310210": 3, "310520": 3, "251020": 1}, []),
    "urea": ("fertilizer", "urea fertilizer", {"310210": 3, "310520": 1}, []),
    "paint": ("paint", "paint and varnish", {"320890": 3, "320990": 3, "321490": 1, "381400": 1}, []),
    "ink": ("paint", "writing and drawing ink", {"321590": 3}, []),
    "perfume": ("cosmetics", "perfume", {"330300": 3, "330741": 2, "330499": 1}, []),
    "name_330300": ("cosmetics", "perfumes and toilet waters (name lookup)", {"330300": 3, "330741": 1, "330499": 1}, []),
    "skincare": ("cosmetics", "skin-care cosmetics", {"330499": 3, "330590": 2, "330300": 1}, []),
    "perfume_cosmetics": ("cosmetics", "perfumes and cosmetics", {"330300": 3, "330499": 3, "330590": 2, "330741": 2}, []),
    "soap": ("cleaning", "soap", {"340119": 3, "340220": 2, "340290": 2, "340211": 1}, []),
    "detergent": ("cleaning", "detergent and cleaning preparations", {"340220": 3, "340290": 3, "340211": 2, "340119": 1}, []),
    "lubricant": ("petroleum", "lubricating preparations", {"340399": 3, "271000": 1}, []),
    "adhesive": ("adhesives", "glues and adhesives", {"350610": 3, "350691": 3, "350699": 3}, []),
    "solvent": ("paint", "solvents and thinners", {"381400": 3, "320890": 1}, []),
    "antifreeze": ("chemicals_misc", "antifreeze", {"382000": 3}, []),
    # --- plastics, rubber, leather, wood, paper
    "plastic_bottles": ("plastics", "plastic bottles", {"392330": 3, "392350": 2, "392690": 1}, ["420229"]),
    "code_392330": ("plastics", "plastic bottles (code 392330)", {"392330": 3, "392350": 1}, []),
    "plastic_tape": ("plastics", "self-adhesive plastic film and tape", {"391910": 3, "590610": 2, "392020": 1}, ["350610"]),
    "rubber_belts": ("rubber", "rubber belts", {"401010": 3, "401099": 3, "401699": 1}, []),
    "gaskets": ("rubber", "rubber gaskets and seals", {"401693": 3, "401699": 2}, []),
    "leather": ("leather", "leather", {"410422": 3, "410431": 3, "410229": 2}, []),
    "name_leather": ("leather", "leather (heading lookup)", {"410422": 3, "410431": 3, "410229": 1}, []),
    "handbags": ("bags", "handbags", {"420221": 3, "420222": 3, "420229": 3, "420292": 1, "420299": 1}, ["392330", "481820"]),
    "leather_handbags": ("bags", "leather handbags", {"420221": 3, "420222": 1, "420229": 1}, ["410422"]),
    "tennis_shoes": ("footwear", "tennis and basketball shoes", {"640411": 3, "640319": 2, "640399": 1}, []),
    "fur": ("fur", "fur articles", {"430310": 3, "430390": 2}, []),
    "wood_articles": ("wood", "wooden articles", {"442190": 3, "442090": 2, "440391": 1}, []),
    "cork": ("wood", "cork products", {"450410": 3, "450490": 3}, []),
    "baskets": ("wood", "basketwork and wickerwork", {"460210": 3, "460290": 3}, []),
    "paper_scrap": ("paper", "waste paper", {"470710": 3}, []),
    "baby_diapers": ("paper", "baby diapers and napkins", {"481840": 3, "481820": 1}, []),
    "labels": ("paper", "paper labels", {"482110": 3, "482190": 3}, []),
    "name_book": ("print", "printed book (name lookup)", {"490199": 3, "490110": 1}, []),
    "calendars": ("print", "calendars", {"491000": 3}, []),
    "poster": ("print", "printed posters", {"491199": 3, "491110": 1}, []),
    # --- textiles & apparel
    "wool_yarn": ("textile_yarn", "wool yarn", {"510710": 3}, []),
    "raw_cotton": ("textile_cotton", "raw cotton", {"520100": 3}, []),
    "jute": ("textile_yarn", "jute yarn and fabric", {"530720": 3, "531010": 3}, []),
    "sewing_thread": ("textile_yarn", "sewing thread", {"550810": 3, "550320": 1}, []),
    "name_sewing_thread": ("textile_yarn", "synthetic staple-fibre sewing thread (name lookup)", {"550810": 3, "550320": 1}, []),
    "rope": ("textile_yarn", "rope and cordage", {"560790": 3, "560900": 3}, []),
    "carpets": ("floor_covering", "carpets", {"570190": 3, "570232": 3, "570500": 3}, []),
    "terry_fabric": ("textile_fabric", "terry towelling fabric", {"580610": 3, "630293": 1}, []),
    "knitted_fabric": ("textile_fabric", "knitted fabric", {"600299": 3}, []),
    "dresses": ("apparel_women", "dresses", {"610442": 3, "620442": 3}, []),
    "cotton_tshirts": ("apparel_knit", "cotton t-shirts", {"610910": 3, "610990": 1}, ["620530"]),
    "code_610910": ("apparel_knit", "cotton t-shirts (code 610910)", {"610910": 3, "610990": 1}, []),
    "sweaters": ("apparel_knit", "sweaters and pullovers", {"611030": 3, "611090": 3}, []),
    "socks": ("apparel_knit", "cotton hosiery", {"611592": 3}, []),
    "trousers": ("apparel_woven", "trousers", {"620343": 3, "620462": 3}, []),
    "womens_clothing": ("apparel_women", "women's clothing", {"610442": 3, "620442": 3, "620433": 3, "620462": 3, "620630": 3,
                                                           "620690": 3, "621050": 3, "610910": 1, "610990": 1, "611030": 1, "611090": 1}, ["620343", "620530"]),
    "blankets": ("home_textile", "blankets", {"630140": 3}, []),
    "bed_linen": ("home_textile", "bed linen", {"630231": 3, "630140": 1, "630293": 1}, []),
    "used_clothes": ("apparel_other", "used clothing", {"630900": 3}, []),
    "sports_shoes": ("footwear", "sports shoes", {"640319": 3, "640411": 3, "640340": 1, "640399": 1, "640299": 1}, []),
    "safety_shoes": ("footwear", "safety shoes with metal toe-cap", {"640340": 3, "640399": 1}, []),
    "heading_6403": ("footwear", "footwear of heading 6403", {"640319": 3, "640340": 3, "640399": 3, "640299": 1, "640411": 1}, []),
    "hats": ("headgear", "hats", {"650590": 3, "650700": 1}, []),
    "safety_helmet": ("headgear", "safety helmets", {"650610": 3}, ["650590"]),
    "umbrellas": ("accessories", "umbrellas", {"660110": 3, "660199": 3}, []),
    "wigs": ("accessories", "wigs and false eyelashes", {"670419": 3, "670490": 3}, []),
    # --- glass, ceramics, jewellery, metals
    "paving": ("ceramics", "ceramic paving", {"690790": 3}, []),
    "tableware": ("ceramics", "ceramic tableware", {"691190": 3, "691200": 3, "701399": 1}, []),
    "glassware": ("glass", "glassware", {"701399": 3, "691200": 1}, []),
    "jewellery": ("jewellery", "jewellery", {"711319": 3, "711790": 3, "711620": 2, "711590": 1}, []),
    "ferro_alloys": ("metals_misc", "ferro-alloys", {"720230": 3, "720249": 3}, []),
    "aluminium_scrap": ("metal_scrap", "aluminium scrap", {"760200": 3, "720449": 1, "750300": 1}, []),
    "name_aluminium_scrap": ("metal_scrap", "aluminium waste and scrap (name lookup)", {"760200": 3, "720449": 1, "750300": 1}, []),
    "steel_pipes": ("pipes", "steel pipes and tubes", {"730410": 3, "730630": 3, "741220": 1, "830790": 1}, []),
    "fasteners": ("fasteners", "screws, bolts and nuts", {"731815": 3, "731816": 3, "731822": 3, "731824": 3, "731829": 3}, []),
    "bolts": ("fasteners", "bolts and nuts", {"731815": 3, "731816": 2}, []),
    "titanium": ("metals_misc", "titanium", {"810890": 3}, []),
    "hand_tools": ("tools", "hand tools", {"820551": 3, "820559": 3, "820600": 3, "820740": 2}, []),
    "door_hardware": ("hardware", "door and building hardware", {"830241": 3, "830260": 3, "830150": 2}, []),
    # --- machinery, electrical, vehicles
    "oil_filters": ("engine", "engine oil filters", {"842123": 3}, []),
    "computer_storage": ("computers", "computer storage units", {"847193": 3, "847199": 2, "847330": 1}, []),
    "valves": ("machinery", "valves and taps", {"848190": 3}, []),
    "juicers": ("appliances", "juice extractors and food mixers", {"850940": 3}, []),
    "spark_plugs": ("engine", "spark plugs", {"851110": 3}, ["840991"]),
    "headphones": ("audio", "headphones", {"851830": 3, "851829": 1}, []),
    "name_headphones": ("audio", "headphones (name lookup)", {"851830": 3, "851829": 1}, []),
    "television": ("electronics", "television receivers", {"852810": 3}, []),
    "pcb": ("electronics", "printed circuits", {"853400": 3}, []),
    "switches": ("electronics", "electrical switches", {"853650": 3, "853690": 2, "853710": 1}, []),
    "cables": ("electronics", "insulated cables with connectors", {"854441": 3}, []),
    "tractors": ("vehicles", "road tractors", {"870120": 3}, ["870421"]),
    "cars": ("vehicles", "diesel passenger cars", {"870332": 3, "870421": 2}, []),
    "heading_8708": ("vehicle_parts", "vehicle parts of heading 8708", {"870810": 3, "870892": 3, "870899": 3}, []),
    "bumper": ("vehicle_parts", "vehicle bumpers", {"870810": 3, "870892": 1, "870899": 1}, []),
    "surveying": ("instruments", "surveying equipment", {"901590": 3, "903140": 2}, []),
    "prosthetics": ("instruments", "artificial body parts", {"902130": 3}, []),
    "watches": ("watches", "wrist watches", {"910221": 3, "910229": 3, "910299": 3, "911410": 1}, []),
    "violin": ("music", "violins", {"920210": 3, "920290": 1}, []),
    "furniture_bedroom": ("furniture", "bedroom furniture", {"940350": 3}, ["940330"]),
    "furniture_office": ("furniture", "wooden office furniture", {"940330": 3, "940360": 1}, ["940350"]),
    "lamps": ("lighting", "electric lamps", {"940540": 3}, []),
    "toys": ("toys", "toys", {"950390": 3, "950490": 1}, []),
    "sports_equipment": ("sports", "sports and outdoor equipment", {"950691": 3, "950699": 3}, []),
    "toothbrush": ("brushes", "toothbrushes", {"960321": 3, "960390": 1}, []),
    "pencils": ("stationery", "pencils and crayons", {"960910": 3, "960990": 2}, []),
    "artwork": ("art", "hand-painted artwork", {"970110": 3}, []),
    "name_tractors": ("vehicles", "tractors (heading lookup)", {"870120": 3}, []),
    "name_calendars": ("print", "calendars (heading lookup)", {"491000": 3}, []),
    "name_coffee": ("coffee", "coffee (heading lookup)", {"090111": 3, "090121": 3}, []),
    "name_cork_tile": ("wood", "agglomerated cork tile (name lookup)", {"450410": 3, "450490": 1}, []),
    # --- ambiguous umbrellas (broad, several readings; grade 2 = plausible reading)
    "amb_oil": ("amb_oil", "oil (several readings)", {"150990": 2, "151490": 2, "151590": 2, "270900": 2, "271000": 2, "340399": 2}, []),
    "amb_bags": ("amb_bags", "bags (several readings)", {"420221": 2, "420222": 2, "420229": 2, "420292": 2, "420299": 2}, []),
    "amb_steel": ("amb_steel", "steel (several readings)", {"730410": 2, "730630": 2, "731815": 2, "731816": 2, "731822": 2, "731824": 2, "731829": 2, "732690": 2}, []),
    "amb_tubes": ("amb_tubes", "tubes (several readings)", {"730410": 2, "730630": 2, "830790": 2, "741220": 1, "701110": 1}, []),
    "amb_cotton": ("amb_cotton", "cotton (several readings)", {"520100": 2, "520842": 2, "610442": 2, "610910": 2, "611592": 2, "620442": 2, "620462": 2, "620630": 2, "630231": 2}, []),
    "amb_plastic": ("amb_plastic", "plastic (several readings)", {"391910": 2, "392020": 2, "392330": 2, "392350": 2, "392690": 2, "590390": 1}, []),
    "amb_wood": ("amb_wood", "wood (several readings)", {"440391": 2, "442090": 2, "442190": 2, "940330": 2, "940350": 2, "940360": 2}, []),
    "amb_glass": ("amb_glass", "glass (several readings)", {"700910": 2, "701110": 2, "701399": 2, "701910": 2}, []),
    "amb_paper": ("amb_paper", "paper (several readings)", {"470710": 2, "481820": 2, "481840": 2, "482110": 2, "482190": 2}, []),
    # --- no-match concepts: no positive judgments; hard negatives are the lexically/semantically nearest products
    "nm_battery": ("nm_battery", "lithium-ion battery cells", {}, ["851110", "853650"]),
    "nm_solar": ("nm_solar", "solar panels", {}, ["853710", "680911"]),
    "nm_wheelchair": ("nm_wheelchair", "wheelchairs", {}, ["902130", "940360"]),
    "nm_salmon": ("nm_salmon", "frozen salmon fillets", {}, ["030342", "030343", "030349"]),
    "nm_drone": ("nm_drone", "unmanned aerial vehicles", {}, ["870120", "901590"]),
    "nm_lng": ("nm_lng", "liquefied natural gas", {}, ["270900", "271000"]),
    "nm_camel": ("nm_camel", "live camels", {}, ["060299"]),
    "nm_hospital_bed": ("nm_hospital_bed", "hospital beds", {}, ["940350", "902130"]),
    "nm_mining": ("nm_mining", "cryptocurrency mining rigs", {}, ["847199", "847193"]),
    "nm_code": ("nm_code", "code 851712 (not in catalog)", {}, ["851829", "852520"]),
    "nm_listing_code": ("nm_listing_code", "non-existent listing code", {}, []),
    "nm_company": ("nm_company", "lithium battery supplier", {}, []),
}


# ----------------------------------------------------------------------------- query specs
# (type, text, concept, grain, language, constraints, extra)
# constraints may hold "AUTO" markers resolved from the data by evalset.resolve_auto(); market given by name is
# resolved to the canonical numeric market code.
SPECS: list[dict] = []


def q(qtype: str, text: str, concept: str, grain: str = "product", lang: str = "en", c: dict | None = None, **extra):
    SPECS.append({"type": qtype, "text": text, "concept": concept, "grain": grain, "language": lang,
                  "constraints": c or {}, **extra})


# --- exact product / display codes
q("exact_code", "392330", "code_392330")
q("exact_code", "رمز المنتج 392330", "code_392330", lang="mixed", gloss="product code 392330")
q("exact_code", "HS 030342", "code_030342")
q("exact_code", "0203.29", "code_020329", note="dotted heading notation of code 020329")
q("exact_code", "090121", "code_090121")
q("exact_code", "610910", "code_610910")
q("exact_code", "6403", "heading_6403", note="4-digit heading: every code under 6403 is highly relevant")
q("exact_code", "8708", "heading_8708", note="4-digit heading")
q("exact_code", "20230", "code_020230", note="code typed WITHOUT its leading zero; the user intent is 020230 (frozen beef). "
  "Codes are strings; a research baseline should not silently repair it, so this is a deliberate hard case.")
q("exact_code", "392330", "code_392330", grain="listing", note="code lookup at listing grain: listings of that product")
q("exact_code", "LST-000159", "listing_code", grain="listing", target="LST-000159", note="display-code lookup")
q("exact_code", "CMP-000249", "company_code", grain="company", target="CMP-000249", note="company display-code lookup")
q("exact_code", "851712", "nm_code", expected="no_match", note="valid-looking 6-digit code absent from the catalog")
q("exact_code", "LST-999999", "nm_listing_code", grain="listing", expected="no_match", note="non-existent display code")

# --- exact names / headings (verbatim catalog strings)
q("exact_name", "Perfumes and toilet waters", "name_330300")
q("exact_name", "Liquid refined rapeseed oil", "name_151490")
q("exact_name", "One printed paperback book", "name_book")
q("exact_name", "Headphones, earphones and combined microphone/speaker sets", "name_headphones")
q("exact_name", "Aluminium: waste and scrap", "name_aluminium_scrap")
q("exact_name", "Tractors", "name_tractors")
q("exact_name", "Cement", "name_cement")
q("exact_name", "Coffee", "name_coffee")
q("exact_name", "Calendars", "name_calendars")
q("exact_name", "Leather", "name_leather")
q("exact_name", "Synthetic staple-fibre sewing thread sold by net mass", "name_sewing_thread")
q("exact_name", "One agglomerated cork tile", "name_cork_tile", grain="listing")
q("exact_name", "Trelrilan Supply Trading", "company_name", grain="company", target="Trelrilan Supply Trading")

# --- short English keyword queries
for text, concept in [("frozen tuna", "tuna_frozen"), ("olive oil", "olive_oil"), ("roasted coffee", "roasted_coffee"),
                      ("cotton t-shirts", "cotton_tshirts"), ("sesame seeds", "sesame"), ("portland cement", "cement"),
                      ("urea fertilizer", "urea"), ("crude petroleum oil", "crude_oil"),
                      ("wooden office furniture", "furniture_office"), ("leather handbags", "leather_handbags"),
                      ("hand tools", "hand_tools"), ("spark plugs", "spark_plugs"), ("wrist watches", "watches"),
                      ("baby napkins", "baby_diapers"), ("frozen beef", "beef_frozen"), ("dates", "dates"),
                      ("green tea", "tea"), ("chocolate bars", "chocolate"), ("jute fabric", "jute"),
                      ("steel pipes", "steel_pipes"), ("toys", "toys"), ("vehicle bumpers", "bumper")]:
    q("keyword", text, concept)
q("keyword", "frozen tuna", "tuna_frozen", grain="listing")
q("keyword", "olive oil", "olive_oil", grain="listing")
q("keyword", "wrist watches", "watches", grain="listing")
q("keyword", "steel pipes", "steel_pipes", grain="listing")
q("keyword", "skin care cosmetics", "skincare", grain="listing")

# --- paraphrases (no shared head noun with the catalog wording where possible)
for text, concept in [
    ("fish caught at sea and sold frozen such as skipjack", "skipjack"),
    ("a drink made by pressing fruit with no alcohol", "juice"),
    ("things you use to brush your teeth", "toothbrush"),
    ("diapers for infants", "baby_diapers"),
    ("bags that women carry on the shoulder", "handbags"),
    ("watches that you wear on your wrist", "watches"),
    ("wooden furniture for a bedroom", "furniture_bedroom"),
    ("hard hat to protect workers' heads", "safety_helmet"),
    ("food for pet cats and dogs", "pet_food"),
    ("metal screws and bolts to hold things together", "fasteners"),
    ("sweet food made from cocoa", "chocolate"),
    ("appliance for squeezing juice from fruit", "juicers"),
    ("string instrument played with a bow", "violin"),
    ("liquid that stops a car engine freezing in winter", "antifreeze"),
    ("woven floor coverings for a living room", "carpets"),
    ("shoes for playing basketball and tennis", "tennis_shoes"),
    ("sticky plastic film rolls for sealing parcels", "plastic_tape"),
]:
    q("paraphrase", text, concept)

# --- typos
for text, concept in [("froen tuna", "tuna_frozen"), ("oliv oil", "olive_oil"), ("cofee roasted", "roasted_coffee"),
                      ("chokolate bars", "chocolate"), ("cement portlnd", "cement"), ("fertilser urea", "urea"),
                      ("headfones", "headphones"), ("umberella", "umbrellas"), ("perfum", "perfume"),
                      ("alluminium scrap", "aluminium_scrap"), ("tomatoe", "tomatoes"), ("sesame sead", "sesame"),
                      ("lether handbags", "leather_handbags"), ("wrist watchs", "watches")]:
    q("typo", text, concept)

# --- Arabic (catalog text is English only: these probe the vocabulary gap honestly)
for text, concept, gloss in [
    ("تونة مجمدة", "tuna_frozen", "frozen tuna"), ("زيت الزيتون", "olive_oil", "olive oil"),
    ("قهوة محمصة", "roasted_coffee", "roasted coffee"), ("شاي أخضر", "tea", "green tea"), ("تمور", "dates", "dates"),
    ("أسمنت بورتلاند", "cement", "portland cement"), ("سماد اليوريا", "urea", "urea fertilizer"),
    ("عطور", "perfume", "perfumes"), ("حقائب يد نسائية", "handbags", "women's handbags"),
    ("ساعات يد", "watches", "wrist watches"), ("أثاث مكتبي خشبي", "furniture_office", "wooden office furniture"),
    ("ملابس نسائية", "womens_clothing", "women's clothing"), ("أحذية رياضية", "sports_shoes", "sports shoes"),
    ("خردة الألمنيوم", "aluminium_scrap", "aluminium scrap"), ("بذور السمسم", "sesame", "sesame seeds"),
    ("مياه معدنية", "mineral_water", "mineral water"), ("شوكولاتة", "chocolate", "chocolate"),
    ("سماعات الرأس", "headphones", "headphones"),
]:
    q("arabic", text, concept, lang="ar", gloss=gloss)
q("arabic", "حقائب يد نسائيه", "handbags", lang="ar", gloss="women's handbags (ta-marbuta written as ha: orthographic variant)")

# --- structured commercial constraints (AUTO values are resolved from the real listings)
q("structured", "olive oil from {market}", "olive_oil", "listing", c={"market_code": "AUTO"})
q("structured", "frozen tuna from {market} under {price} USD per KG", "tuna_frozen", "listing",
  c={"market_code": "AUTO", "max_unit_price_usd": "AUTO"})
q("structured", "roasted coffee in {market} with MOQ at most {moq} kg", "roasted_coffee", "listing",
  c={"market_code": "AUTO", "max_moq": "AUTO", "unit": "KG"})
q("structured", "cotton t-shirts under {price} USD per piece", "cotton_tshirts", "listing", c={"max_unit_price_usd": "AUTO", "unit": "PCS"})
q("structured", "plastic bottles with at least {stock} pieces in stock", "plastic_bottles", "listing",
  c={"min_stock": "AUTO", "unit": "PCS", "status_scope": "active_only"})
q("structured", "active cement listings only", "cement", "listing", c={"status_scope": "active_only"})
q("structured", "fertilizer from {market}", "fertilizer", "listing", c={"market_code": "AUTO"})
q("structured", "wrist watches from {market} with MOQ at most {moq}", "watches", "listing", c={"market_code": "AUTO", "max_moq": "AUTO"})
q("structured", "chocolate under {price} USD per kg", "chocolate", "listing", c={"max_unit_price_usd": "AUTO", "unit": "KG"})
q("structured", "tuna from Sweden", "tuna_frozen", "listing", c={"market_code": "Sweden"}, expected="no_match",
  note="product exists, but not from the requested market: a mandatory constraint with no satisfying candidate")
q("structured", "olive oil from Japan", "olive_oil", "listing", c={"market_code": "Japan"}, expected="no_match",
  note="product exists, but not from the requested market")
q("structured", "products sold per metre", "attr_unit_M", "product", c={"unit": "M"}, note="structured unit filter; text alone cannot express it")
q("structured", "goods sold by square metre", "attr_unit_M2", "product", c={"unit": "M2"})
q("structured", "suppliers based in {market}", "attr_supplier_market", "company", c={"role": "supplier", "market_code": "AUTO"})
q("structured", "importers in {market}", "attr_importer_market", "company", c={"role": "importer", "market_code": "AUTO"})

# --- complex sourcing requests
q("complex", "frozen beef or chicken from {market} with MOQ at most {moq} kg", "meat_beef_poultry", "listing",
  c={"market_code": "AUTO", "max_moq": "AUTO"}, note="OR over two products; only one is sold from any single market")
q("complex", "reliable supplier of olive oil or other vegetable oil, minimum order under {moq} litres and below {price} USD per litre",
  "veg_oil", "listing", c={"max_moq": "AUTO", "max_unit_price_usd": "AUTO", "unit": "L"},
  unsupported=["supplier reliability / reputation"])
q("complex", "halal certified frozen chicken supplier", "poultry", "listing", unsupported=["halal certification"],
  note="certification is not a field in the dataset")
q("complex", "ISO 9001 certified manufacturer of steel pipes with delivery within 30 days", "steel_pipes", "listing",
  unsupported=["ISO 9001 certification", "delivery lead time"])
q("complex", "cheapest cotton t-shirts in stock", "cotton_tshirts", "listing", c={"status_scope": "active_only"},
  unsupported=["sort order: cheapest first"])
q("complex", "I want to buy 500 kg of roasted coffee", "roasted_coffee", "listing",
  c={"unit": "KG", "min_stock": 500, "max_moq": 500, "status_scope": "active_only"},
  note="quantity 500 kg means MOQ <= 500 <= stock (increments and max-order are NOT checked here; see notebook 07)")
q("complex", "need 20 pieces of wrist watches", "watches", "listing",
  c={"unit": "PCS", "min_stock": 20, "max_moq": 20, "status_scope": "active_only"})
q("complex", "أريد مورد قهوة محمصة بكمية 500 كجم", "roasted_coffee", "listing", lang="ar",
  c={"unit": "KG", "min_stock": 500, "max_moq": 500, "status_scope": "active_only"},
  gloss="I want a supplier of roasted coffee, quantity 500 kg")
q("complex", "suppliers who sell both coffee and tea", "and_coffee_tea", "company", c={"role": "supplier"}, expected="no_match",
  note="AND semantics: in this release no supplier portfolio holds both a coffee and a tea product (suppliers holding only one are grade 1)")
q("complex", "importer of fertilizer in {market}", "fertilizer", "company", c={"role": "importer", "market_code": "AUTO"})
q("complex", "bulk frozen fish such as tuna in cartons of 20 kg", "tuna_frozen", "product",
  unsupported=["packaging: cartons of 20 kg"], note="packaging size is not a catalog field")

# --- ambiguous / under-specified (expected behavior: ask for clarification; broad judgments for diagnosis)
for text, concept in [("oil", "amb_oil"), ("bags", "amb_bags"), ("steel", "amb_steel"), ("tubes", "amb_tubes"),
                      ("cotton", "amb_cotton"), ("plastic", "amb_plastic"), ("wood", "amb_wood"),
                      ("glass", "amb_glass"), ("paper", "amb_paper")]:
    q("ambiguous", text, concept, expected="clarification")
q("ambiguous", "زيت", "amb_oil", lang="ar", expected="clarification", gloss="oil")

# --- no-match (nothing in the catalog satisfies the request)
for text, concept, lang, gloss in [
    ("lithium-ion battery cells", "nm_battery", "en", None), ("solar panels", "nm_solar", "en", None),
    ("wheelchairs", "nm_wheelchair", "en", None), ("frozen salmon fillets", "nm_salmon", "en", None),
    ("unmanned aerial vehicles drones", "nm_drone", "en", None), ("liquefied natural gas", "nm_lng", "en", None),
    ("live camels", "nm_camel", "en", None), ("hospital beds", "nm_hospital_bed", "en", None),
    ("cryptocurrency mining machines", "nm_mining", "en", None),
    ("بطاريات ليثيوم", "nm_battery", "ar", "lithium batteries"),
]:
    q("no_match", text, concept, lang=lang, expected="no_match", **({"gloss": gloss} if gloss else {}))
q("no_match", "supplier of lithium batteries", "nm_company", "company", expected="no_match")

# --- company grain (supplier / importer discovery through portfolios)
q("keyword", "frozen tuna suppliers", "tuna_frozen", "company", c={"role": "supplier"})
q("keyword", "importers of roasted coffee", "roasted_coffee", "company", c={"role": "importer"})
q("structured", "olive oil supplier in {market}", "olive_oil", "company", c={"role": "supplier", "market_code": "AUTO"})
q("keyword", "cotton t-shirt exporters", "cotton_tshirts", "company", c={"role": "supplier"})
q("arabic", "موردو زيت الزيتون", "olive_oil", "company", lang="ar", c={"role": "supplier"}, gloss="olive oil suppliers")
q("typo", "suppliers of choclate", "chocolate", "company", c={"role": "supplier"})
q("structured", "wholesale distributor in Bahamas", "attr_wholesale_bahamas", "company",
  c={"business_type": "wholesale_distributor", "market_code": "Bahamas"})
q("paraphrase", "company that sells perfumes and cosmetics", "perfume_cosmetics", "company")

INTENT = {"exact_code": "code_lookup", "exact_name": "name_lookup", "keyword": "product_search",
          "paraphrase": "product_search", "typo": "product_search", "arabic": "product_search",
          "structured": "constrained_search", "complex": "sourcing_request", "ambiguous": "explore_ambiguous",
          "no_match": "no_match_probe"}
GRAIN_INTENT = {"listing": "listing_search", "company": "supplier_search"}

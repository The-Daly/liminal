"""Art IDs and gameplay families. Never infer an item from an arbitrary asset path."""
from dataclasses import dataclass

FIXED_FEED = frozenset({"weapon_ld_sks", "weapon_ld_mosin", "weapon_ld_m700", "weapon_ld_vpo215"})
# Camera-only animation origins on the three classic display models (UE cm).
CLASSIC_ACTION = {"mosin": -22.35, "m700": -21.15, "vpo215": -17.2}
MODERN_ACTION = {"sv98": -19.442, "dvl10": -18.344, "axmc": -21.791, "t5000": -19.991}
ANIMATED_ACTION = {**CLASSIC_ACTION, **MODERN_ACTION}


# Upper grip centres in the shared Blender pivot. Stock length shifts this
# point independently of overall span, even on related receiver shapes.
GRIP_X = {
    "m16a2": -16.22, "727": -11.38, "m4a1": -12.88, "416a5": -12.42,
    "mcx": -9.23, "spear": -13.43, "scar_l": -11.66, "scar_h": -12.93,
    "g36": -12.51, "type20": -13.33, "adar": -14.33, "tx15": -13.21,
    "ak74": -13.22, "ak74u": -7.46, "akm": -10.72, "ak101": -12.57,
    "ak102": -10.45, "ak103": -13.87, "ak104": -9.95, "ak105": -9.65,
    "ak12": -12.30, "mk47": -11.55, "rd704": -11.55, "nl545": -12.80,
}


# Stock wrists and sculpted handles in the centred long-model artwork (X, Z).
LONG_GRIPS = {
    "mosin": (-28.75, -5.6), "m700": (-27.15, -7.5), "vpo215": (-24., -6.2),
    "sv98": (-22.48, -10.23), "dvl10": (-20.90, -10.23), "t5000": (-22.98, -10.23),
    "axmc": (-25., -10.23), "ak50": (-27.22, -11.58),
    "svd": (-24.82, -10.23), "svds": (-22.11, -10.23),
}


# Uncentred marksman artwork uses the stock wrist or the flared handle section.
MARKS_GRIPS = {
    "sks": (-18.9, -4.3), "op_sks": (-21.2, -5.4), "vepr_hunter": (-21.7, -6.25),
    "m21_sws": (-19.9, -4.8), "m1a": (-20., -4.2), "sr25": (-15.55, -11.2),
    "rsass": (-15.02, -11.2), "sa58": (-16.46, -11.2), "vz58": (-15.84, -11.2),
}

SHADOW_GRIPS = {
    "velociraptor": (-12.01, -10.9), "val": (-12.58, -10.9), "vss": (-14.69, -10.9),
    "vsk94": (-9.64, -10.9), "tkpd": (-9.09, -10.9),
}

# Compact grips use the middle section of the sculpted palm curve (X, Z).
COMPACT_GRIPS = {
    "mdr": (1.16, -10.9), "aug_a3": (-3.77, -11.6),
    "qbz191": (-11.57, -11.2), "ash12": (-3.09, -12.7),
}


def check_grip(key, center_x, midpoint):
    measured = (center_x-midpoint)/10
    if abs(GRIP_X[key]-measured) > .02:
        raise ValueError(f"Update GRIP_X for {key} to {measured:.2f}")


# Palm contacts sampled by the Blender exporters in the shared UE pivot (X, Z).
CURVED_CONTACTS = {
    "rpk74": (1.86, -19.1),
    "velociraptor": (7.19, -15.31), "vz58": (4.08, -14.65),
    "qbz191": (7.39, -17.93),
    "ak74": (1.28, -13.88), "ak74u": (7.22, -12.44), "akm": (4.75, -14.),
    "ak101": (1.53, -13.16), "ak102": (3.61, -11.72), "ak103": (2.43, -14.54),
    "ak104": (5.52, -13.22), "ak105": (4.99, -13.04), "ak12": (2.3, -14.06),
    "mk47": (4.46, -13.94), "rd704": (4.28, -13.4), "nl545": (1.48, -13.7),
}

DRUM_CONTACTS = {"rpk16": (.99, -16.52), "rpd": (-.78, -16.62), "rpdn": (-.78, -16.62)}
CASE_CONTACTS = {
    "pkm": (-5.6, -15.72), "m249": (.43, -17.76),
    "m60": (1.29, -15.87), "uk59l": (-.86, -16.16),
}
MAG_CONTACTS = {
    **DRUM_CONTACTS, **CASE_CONTACTS,
    **CURVED_CONTACTS,
    "val": (4.15, -13.7), "vss": (3.18, -11.17),
    "vsk94": (4.95, -14.05), "tkpd": (4.88, -11.56),
    "mdr": (-7.97, -16.15), "aug_a3": (-14.73, -16.97), "ash12": (-14.3, -19.01),
    "sv98": (-5.19, -9.46), "dvl10": (-4.11, -8.1), "t5000": (-5.74, -10.14),
    "axmc": (-7.53, -11.03), "ak50": (-7.72, -14.72),
    "svd": (-5.66, -11.65), "svds": (-3.83, -10.76),
    "op_sks": (1.99, -8.88), "vepr_hunter": (1.08, -7.32),
    "m21_sws": (1., -9.88), "m1a": (1.49, -10.7), "sr25": (1.2, -12.04),
    "rsass": (1.63, -11.06), "sa58": (2.39, -13.19),
    "m16a2": (-1.22, -13.68), "727": (4.91, -14.76), "m4a1": (3.03, -15.48),
    "416a5": (2.91, -15.18), "mcx": (7.51, -16.02), "spear": (1.37, -15.54),
    "scar_l": (4.42, -14.22), "scar_h": (1.66, -16.62), "g36": (3.9, -16.2),
    "type20": (1.96, -14.46), "adar": (.43, -11.58), "tx15": (2.41, -14.76),
}


def selected_studies(selection):
    """Validate a comma-separated batch before a tool changes any assets."""
    keys = selection.split(",") if selection is not None else list(STUDIES)
    if set(keys)-STUDIES.keys() or len(set(keys)) != len(keys):
        raise ValueError(f"Unexpected or repeated study: {keys}")
    return keys


@dataclass(frozen=True)
class Entry:
    label: str
    family: str
    sockets: str  # R: reflex, S: survey scope, L: field light (in-game slots)
    half_span: float  # Imported silhouette bounds in UE centimetres, not physical specifications.
    crown: float
    depth: float


STUDIES = {
    "m16a2": Entry("M16A2", "Field", "SL", 50.8, 8, 18.7),
    "727": Entry("Colt 727", "Compact", "RL", 35, 7.1, 20.5),
    "m4a1": Entry("M4A1", "Field", "RSL", 42.8, 5.5, 21.7),
    "416a5": Entry("416A5", "Field", "RSL", 41.2, 6.3, 21.2),
    "mcx": Entry("MCX", "Field", "RSL", 35.1, 5.2, 22.6),
    "spear": Entry("SPEAR", "Field", "SL", 46.4, 6.3, 21.8),
    "scar_l": Entry("SCAR-L", "Field", "RL", 39.9, 6.3, 19.6),
    "scar_h": Entry("SCAR-H", "Field", "SL", 48.4, 6.3, 23.6),
    "mdr": Entry("MDR", "Compact", "RL", 32.7, 5.6, 21.5),
    "aug_a3": Entry("AUG A3", "Compact", "RS", 38.1, 7.2, 23.5),
    "g36": Entry("G36", "Field", "RL", 43.5, 10.6, 22.9),
    "qbz191": Entry("QBZ191", "Field", "RSL", 43.6, 5.6, 24.4),
    "type20": Entry("Type20", "Field", "RS", 40.7, 5.2, 20),
    "ak74": Entry("AK74", "Field", "SL", 47, 5.1, 22.4),
    "ak74u": Entry("AK74U", "Compact", "RL", 35.4, 5.1, 20.3),
    "akm": Entry("AKM", "Field", "L", 46.3, 5.1, 23.3),
    "ak101": Entry("AK101", "Field", "R", 45.7, 5.1, 20.8),
    "ak102": Entry("AK102", "Compact", "RL", 37.4, 5.1, 18.5),
    "ak103": Entry("AK103", "Field", "S", 45.5, 5.1, 24.6),
    "ak104": Entry("AK104", "Compact", "RL", 38.6, 5.1, 22.1),
    "ak105": Entry("AK105", "Compact", "SL", 40.4, 5.1, 21.2),
    "ak12": Entry("AK12", "Field", "RSL", 46.8, 3.9, 22.8),
    "sa58": Entry("SA58", "Field", "SL", 53.9, 4.6, 18.5),
    "vz58": Entry("Vz58", "Field", "L", 43, 3.9, 20.8),
    "velociraptor": Entry("Velociraptor", "Compact", "R", 34, 4.8, 21.4),
    "nl545": Entry("NL545", "Field", "RL", 48.1, 3.9, 21.9),
    "mk47": Entry("Mk47", "Field", "RS", 44.8, 4.5, 23.5),
    "rd704": Entry("RD704", "Field", "RL", 42.7, 4.1, 22.6),
    "val": Entry("VAL", "Field", "S", 43.3, 4.9, 19),
    "ash12": Entry("ASh12", "Field", "RL", 38.1, 10.4, 24.9),
    "sks": Entry("SKS", "Field", "", 49.7, 3.8, 11.3),
    "op_sks": Entry("OP-SKS", "Field", "S", 48.7, 4.5, 11.9),
    "adar": Entry("ADAR", "Field", "RS", 49.6, 4.7, 18.5),
    "tx15": Entry("TX15", "Field", "RSL", 45.1, 5.2, 20.5),
    "vepr_hunter": Entry("Vepr Hunter", "Field", "S", 45.8, 2.8, 13.8),
    "vsk94": Entry("VSK94", "Compact", "SL", 41.7, 4.1, 19.5),
    "tkpd": Entry("TKPD", "Field", "", 36.9, 4.3, 16.8),
    "svd": Entry("SVD", "Marksman", "S", 60.4, 4.4, 16.9),
    "svds": Entry("SVDS", "Marksman", "SL", 49, 4.4, 16.3),
    "m21_sws": Entry("M21 SWS", "Marksman", "S", 55.2, 4, 13.4),
    "m1a": Entry("M1A", "Marksman", "RS", 52.1, 3.6, 14.7),
    "sr25": Entry("SR25", "Marksman", "SL", 52.7, 3.5, 17.4),
    "rsass": Entry("RSASS", "Marksman", "SL", 50.7, 3.7, 17.4),
    "vss": Entry("VSS", "Marksman", "S", 46.9, 4.9, 15.6),
    "mosin": Entry("Mosin", "Long", "", 59, 4.4, 13.8),
    "m700": Entry("M700", "Long", "S", 53.7, 2.5, 12.1),
    "sv98": Entry("SV98", "Long", "S", 55.5, 3.6, 16.3),
    "dvl10": Entry("DVL10", "Long", "SL", 50.6, 3.2, 16.3),
    "t5000": Entry("T5000", "Long", "S", 58.5, 3.8, 16.3),
    "vpo215": Entry("VPO215", "Long", "", 47.2, 2.4, 12.5),
    "axmc": Entry("AXMC", "Long", "SL", 59.6, 4.1, 16.3),
    "ak50": Entry("AK50", "Long", "S", 67.5, 5.9, 21.1),
    "rpk74": Entry("RPK74", "Support", "S", 52, 7.74, 26.6),
    "rpk16": Entry("RPK16", "Support", "RL", 45, 8.70, 22.6),
    "pkm": Entry("PKM", "Support", "R", 56.5, 8.41, 20.4),
    "m249": Entry("M249", "Support", "RL", 48, 9.65, 23.8),
    "m60": Entry("M60", "Support", "R", 55, 8.64, 20.8),
    "uk59l": Entry("UK59L", "Support", "", 54, 9.35, 20.5),
    "rpd": Entry("RPD", "Support", "", 50.5, 8.14, 23.1),
    "rpdn": Entry("RPDN", "Support", "S", 50.5, 8.43, 23.1),
    "nsv": Entry("NSV", "Mounted", "", 66, 17.6, 20.7),
    "m2hb": Entry("M2HB", "Mounted", "", 74, 8.9, 13.7),
    "kpvt": Entry("KPVT", "Mounted", "", 83.5, 7, 11.8),
    "m240": Entry("M240", "Mounted", "RS", 58.5, 15, 20.4),
    "m242": Entry("M242", "Mounted", "", 91.5, 23.3, 23.5),
    "pkmt": Entry("PKMT", "Mounted", "", 50, 6.2, 16.2),
    "m60d": Entry("M60D", "Mounted", "", 49.5, 13.1, 20.8),
}
PORTABLE = {"weapon_ld_"+key: entry for key, entry in STUDIES.items()
            if entry.family != "Mounted"}

RACK_FAMILIES = tuple(dict.fromkeys(entry.family for entry in PORTABLE.values()))
RACK_MODELS = {family: tuple(item for item, entry in PORTABLE.items() if entry.family == family)
               for family in RACK_FAMILIES}


def browse_rack(current, direction):
    """Move within a family or jump to the first model of the next family."""
    step = 1 if direction in ("Right", "Down") else -1
    if current not in PORTABLE:
        family = RACK_FAMILIES[0 if step > 0 else -1]
        return RACK_MODELS[family][0 if step > 0 else -1]
    family = PORTABLE[current].family
    if direction in ("Up", "Down"):
        index = (RACK_FAMILIES.index(family)+step) % len(RACK_FAMILIES)
        return RACK_MODELS[RACK_FAMILIES[index]][0]
    models = RACK_MODELS[family]
    return models[(models.index(current)+step) % len(models)]


def mesh_name(item_id):
    return "Study_" + item_id.removeprefix("weapon_ld_")

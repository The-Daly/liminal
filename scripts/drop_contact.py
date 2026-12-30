"""Stable atlas addresses; weapon cells include their seated magazine."""
import hashlib
import json

# Append only, then rebuild the atlas. Never reorder existing rows.
KEYS = tuple("""
attachment_drift attachment_hush attachment_light attachment_reflex attachment_scope weapon_ld_416a5 weapon_ld_727 weapon_ld_adar
weapon_ld_ak101 weapon_ld_ak102 weapon_ld_ak103 weapon_ld_ak104 weapon_ld_ak105 weapon_ld_ak12 weapon_ld_ak50 weapon_ld_ak74
weapon_ld_ak74u weapon_ld_akm weapon_ld_ash12 weapon_ld_aug_a3 weapon_ld_axmc weapon_ld_dvl10 weapon_ld_g36 weapon_ld_m16a2
weapon_ld_m1a weapon_ld_m21_sws weapon_ld_m249 weapon_ld_m4a1 weapon_ld_m60 weapon_ld_m700 weapon_ld_mcx weapon_ld_mdr
weapon_ld_mk47 weapon_ld_mosin weapon_ld_nl545 weapon_ld_op_sks weapon_ld_pkm weapon_ld_qbz191 weapon_ld_rd704 weapon_ld_rpd
weapon_ld_rpdn weapon_ld_rpk16 weapon_ld_rpk74 weapon_ld_rsass weapon_ld_sa58 weapon_ld_scar_h weapon_ld_scar_l weapon_ld_sks
weapon_ld_spear weapon_ld_sr25 weapon_ld_sv98 weapon_ld_svd weapon_ld_svds weapon_ld_t5000 weapon_ld_tkpd weapon_ld_tx15
weapon_ld_type20 weapon_ld_uk59l weapon_ld_val weapon_ld_velociraptor weapon_ld_vepr_hunter weapon_ld_vpo215 weapon_ld_vsk94 weapon_ld_vss
weapon_ld_vz58 weapon_pipe_shotgun weapon_sawed_off weapon_service_pistol weapon_survey_rifle
nsv m2hb kpvt m240 m242 pkmt m60d
""".split())
COLS, ROWS = 8, 16
PAD = .12


def tile(item):
    index = KEYS.index(item)
    return (index % COLS / COLS, index // COLS / ROWS, 1/COLS, 1/ROWS)


def sources(saved, item):
    from armory_models import MESHES, PARTS
    for mesh in MESHES.get(item) or (PARTS.get(item, "Study_"+item),):
        path = saved / "Models" / ("SM_LD_"+mesh+".fbx")
        yield path if path.is_file() else saved / "FieldGuns" / path.name


def contact_inputs(saved, *, include_atlas=True):
    """Fingerprint the exact inputs checked in Blender, not FBX timestamps."""
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    return {
        "layout": [COLS, ROWS, PAD, *KEYS],
        "atlas": digest(saved / "T_LD_DropContact.png") if include_atlas else None,
        **{item: [digest(path) for path in sources(saved, item)] for item in KEYS},
    }


def verify_contacts(saved):
    path = saved / "DropContact.checked.json"
    if not path.is_file() or json.loads(path.read_text()) != contact_inputs(saved):
        raise RuntimeError("Run scripts/bake_drop_contact.py --check on the full atlas before import")

# Armory | Exterior reference ledger

These are search leads for individual visual studies, **not** source assets,
verified reproductions, technical specifications or an inventory of playable items.
The [field register](GUNS.md) owns item IDs. Keep art separate from balancing.
No source photos, third-party game meshes, marks or UI graphics are imported.

## Range supports

After changing a silhouette, rebuild its contact tile with
`scripts/bake_drop_contact.py`, then run `py scripts/bake_rack_seats.py`
in the art environment with Pillow. Commit the resulting `scripts/rack_seats.py`
if it changes. Use `--check` to compare without writing. Only the upper row
changes models; the three lower rows keep their authored hardware.
After any partial bake, run `py scripts/bake_drop_contact.py --check` without
item IDs. A successful full check or full bake records the FBX and PNG hashes
in Saved/DropContact.checked.json. The editor checks those inputs before
`unreal_drop_contact.py -LDContactTextureOnly` replaces the shared atlas.

Run the station drill with `-LDCatalogReview -LDStudies=m4a1 -LDFiringOnly -LDRackCatalog`.
The M4A1 starts the interaction; browsing then covers every portable catalog
study. Check for `RACK CATALOG PASSED` and inspect the family images for hooks
crossing the model or floating below it. Position checks alone cannot prove contact.

Add `-LDRackViews` to that drill for a HUD-free view of every catalog model.
For art revisions, `-LDRackViews=sv98,dvl10` checks the full rack but only
saves individual views for the listed models. Append this run last with
`--rack` so the new frames take priority.
Run the separate `-LDStationBench` drill for the four originals. Pass both output
folders to `scripts/armory_gallery.py` with `--rack <catalog> --rack <station>`.
The gallery requires a matching frame for each selected weapon and uses Pillow
to reject blank or repeated center rows. Press **W** to toggle the wall view;
use the arrows to compare adjacent models without leaving that view.

## Reviewing actual Unreal captures

For only the 64 portable floor views, use `-LDCatalogReview -LDFloorOnly`
with the station, hub, headquarters and faction flags below. This runs the
drop and pickup checks, not combat. Expect `CATALOG FLOOR PASSED 64`, then
run `py -3 -B scripts/armory_gallery.py Saved/CatalogReview-ID --check-floor`
with Pillow to reject duplicate or low-contrast floor captures.

For paired views, append `-LDFloorAngles` to the Unreal run and
`--require-angles` to the gallery command. This captures the same actor
twice before pickup. Expect 128 distinct floor images and 64 pickups.
Select **Floor angle** or press **A** to alternate between both floor views.
Use the left and right arrows outside the selector to keep that view across models.
Use `--floor-update Saved/CatalogReview-ID` to replace both angles from a
smaller drop run without changing item links. With `--require-angles`, a
replacement overhead capture also needs its own matching rest view.

Run the expedition smoke script with `-LDStationStart -LDHubViews -LDHeadquarters
-LDCatalogReview -LDAllWeaponViews -LDFaction=meg`. Check the log for both
`CATALOG FLOOR PASSED` and `CATALOG COMBAT PASSED`. Include `-LDAllOptics`
and `-LDShotSequence` for the strict gallery command below. In a separate
session replace `-LDAllWeaponViews` with `-LDFiringOnly -LDInspectCatalog` to skip
floor drops and exercise the pack's inspection screen instead of combat.
Check for `LD: INSPECTION PASSED`. The drill clicks each projected marker,
checks the carried options, previews and installs each compatible part,
then records the last selection per mount. Fixed weapons get a bare view.
Keep the same viewport resolution across runs.

For fixed-camera Level 0 reviews, add `--check-firing` to the gallery command
using Python with Pillow (the Blender ModelTools environment includes it).
This requires the action frames and rejects a firing view whose outer wall
samples disagree with the aiming view by more than 30%. It catches stray
editor camera captures, not animation defects. Inspect recoil and smoke
visually using `-LDShotSequence` for the follow-through frames. Pass
`--require-smoke` to require those frames on every portable weapon.
The background check covers Fire, Smoke, Flash, Slide and Pump when present.
The M4A1 hip-fire series uses its own ready frame for comparison. The checker
also rejects low-contrast or duplicate grayscale floor samples on the lit carpet.

From the project root, substitute the output folders printed by Unreal:

```powershell
py -3 -B scripts/armory_gallery.py Saved/CatalogReview-ID --check-firing --require-smoke --require-optics --bench Saved/CatalogReview-BENCHID
```

Open the generated `index.html` in the catalog folder. Pick Bench, Aim, Fire or
Reload and use Previous/Next to compare that view across weapons. Switch
back to Floor to see the loose models. The gallery covers 60 portable studies
and four original weapons. The seven mounted studies below are archived art,
not range equipment or field pickups. For the current wall display, use
`-LDStudies=m4a1 -LDFiringOnly -LDStationBench` in a separate run. Check for
`STATION BENCH PASSED`; inspect the rack captures in that run's folder.
Keep the folders together; pictures are linked,
not embedded. A complete gallery does not replace checking the Unreal logs.

For revised models, use `-LDSideReview` with `-LDInspectCatalog` to capture
the reverse face and supported light close-ups. Append `--bench-update PATH`
to the gallery command for each smaller inspection run. The last folder with
a matching bench frame replaces all bench angles for that weapon. The address
bar tracks the current item and view, e.g. `index.html#item=qbz191&view=Smoke`.

For a floor gallery recorded separately from combat, append
`--combat-update Saved/CatalogReview-ID` for each firing run, oldest first.
The newest run with a reload, ready, aim or fire frame owns that weapon's
entire sequence. Use `--check-firing` to require reload, aim and fire for
every selected weapon. Missing frames are never borrowed from older runs.

Record with `-LDGripReview` and pass `--require-grips` to check ready, aim,
fire and reload plus the expected bolt, pump, slide and individual-round
frames for each model. Filter by motion and press **G** repeatedly to step
through the recorded grip stills or **R** to inspect reload stages. These
samples show contact at specific moments, not continuous animation playback.
The grip checker also compares the lower camera region for repeated poses.
Use `-LDLastRoundReview -LDGripReview -LDStudies=mosin` in the drill to
reproduce the single spare left by a previous weapon before test restocking.
Check for both the pouch return and second cartridge. This is test setup
only; the player does not get free ammunition.

## Interaction references

For a free close-up, close the part list and press **H** to hide the mount
labels. Fixed assemblies already use this view. Right-click for 3x, then
Shift-drag to move the model and drag normally to turn it. Right-click again
to recenter. With the parts list open, zoom stays on the selected fitting
instead so the installed and preview views remain aligned.

Add `-LDDetailReview` to `-LDInspectCatalog` for magnification, pan and
reset checks. Use `--require-detail` when building the gallery and press
**D** or select **3x detail** to review the captured pose.

- [Arma inspection](https://www.youtube.com/watch?v=NLn4H_uviPA): keep the item in view while changing a selection.
- [Tarkov presets](https://www.slythergames.com/2020/01/31/escape-from-tarkov-how-to-edit-presets/): separate compatible options from owned equipment.
- [STALKER fitting](https://www.videogamer.com/guides/stalker-2-all-weapon-attachments/): direct field actions without a second inventory.

Our field bench connects square inventory tiles to the rotating model. Selecting
a tile opens its carried parts only. No automatic purchases or borrowed parts.

## Exterior studies

IDs omit the common `plat_` prefix. A related image is not proof of a variant.
Only use silhouette, finish and wear as cues for original, sealed game props.

| ID | Search lead | Scope |
|---|---|---|
| `m16a2` | [M16A2](https://commons.wikimedia.org/wiki/File%3AAssault_rifle_M16A2.jpg) | Solid stock and long fluted silhouette with an original faded M.E.G. depot stamp and diamond grip pattern. |
| `727` | [Colt 727 family](https://www.namu.moe/w/CAR-15), [period photo discussion](https://www.ar15.com/forums/ar-15/-ARCHIVED-THREAD-Colt-Military-Carbines-Technical-and-Historical-Guide-Repost-Limited-Time-Only-/123-267251/%26page%3D5) | Fixed handle, short ribbed forearm and triangular stock study with an original torn C-27 tag. Period photos have ambiguous variant IDs; not a verified replica. |
| `m4a1` | [M4A1](https://commons.wikimedia.org/wiki/File%3A1-68_AR_Conduct_an_M4A1_Carbine_Qualification_%287327473%29.jpg) | [Flat-top profile](https://commons.wikimedia.org/wiki/File:M4A1-flattop.jpg). The olive cover and torn M.E.G. issue label are original station details. |
| `416a5` | [416A5 in service](https://commons.wikimedia.org/wiki/File:Koninklijke_Marechaussee_-_Special_operator_-_HK416_A5.png) | Dark ribbed silhouette, stepped lower lip, recessed three-stripe panel and paired grip blocks. |
| `mcx` | [MCX Virtus in service](https://commons.wikimedia.org/wiki/File:Sig_MCX_Virtus.jpg) | Compact silhouette, sloped openings, dark inset with five short ribs and a fine checkered palm pad. |
| `spear` | [XM7 field photo](https://commons.wikimedia.org/wiki/File:XM7_rifle.jpg) | Family reference for the longer, warm-toned shell. Original stepped surround with three broad ribs, dark lip and transverse grip tread. |
| `scar_l` | [SCAR-L](https://fnherstal.com/en/security/carbines-rifles/fn-scar-l-mk2/) | Short tan silhouette. Olive L / 03 station tab and A-04 plate are fictional. |
| `scar_h` | [SCAR-H](https://fnherstal.com/en/defence/portable-weapons/fn-scar-h-mk2) | Longer dark silhouette. Canvas H / 12 station tab and B-18 plate are fictional. |
| `mdr` | [MDR](https://en.wikipedia.org/wiki/Desert_Tech_MDR) | Exterior reference |
| `aug_a3` | [AUG A3](https://commons.wikimedia.org/wiki/Category%3ASteyr_AUG_A3_in_Austrian_service) | Exterior reference |
| `g36` | [G36](https://commons.wikimedia.org/wiki/Category%3AHeckler_%26_Koch_G36), [patrol photo](https://commons.wikimedia.org/wiki/File%3A800px-G36bw.jpg) | Open polymer frame, molded side relief. No improvised carrier. Station D-12. |
| `qbz191` | [QBZ191, Zhuhai exhibition, Dan3031949](https://commons.wikimedia.org/wiki/File:QBZ191zhuhai.jpg) | Original stepped cheek cap and ribbed side insert, charcoal finish. |
| `type20` | [Type 20, Camp Otsu side profile](https://commons.wikimedia.org/wiki/File:JGSDF_Type_20_rifle_right_side_view_at_Camp_Otsu_April_27,_2024.jpg) | Exterior study; original tiered fore-end and cheek panel |
| `ak74` | [AK74](https://commons.wikimedia.org/wiki/File%3AAK-74_112143.jpg) | Exterior reference |
| `ak74u` | [AK74U](https://commons.wikimedia.org/wiki/Category%3AAKS-74U) | Exterior reference |
| `akm` | [AKM](https://commons.wikimedia.org/wiki/File%3APolish_AKM_1971%2C_AM.016072%2C_02.jpg) | Exterior reference |
| `ak101` | [AK-100 display](https://commons.wikimedia.org/wiki/File:AK-100s_displayed.jpg) | Long silhouette; original desert inlay and R-02 stamp. |
| `ak102` | [AK-102 exhibition](https://commons.wikimedia.org/wiki/File:AK-102_assault_rifle_at_Engineering_Technologies_2012.jpg) | Short silhouette; squared furniture and C-17 stamp. |
| `ak103` | [AK-103 forum photograph](https://commons.wikimedia.org/wiki/File:AK-103_rifle.jpg) | Original cherry-stained furniture and W-08 stamp. Grain is shaded on the stock and fore-end rather than modeled as raised lines. |
| `ak104` | [AK-104 exhibition](https://commons.wikimedia.org/wiki/File:AK-104_assault_rifle_at_Engineering_Technologies_2012.jpg) | Compact silhouette; original green wedge and K-33 stamp. |
| `ak105` | [AK-105 photo collection](https://commons.wikimedia.org/wiki/Category:AK-105) | Rounded furniture and E-15 stamp are original station details. |
| `ak12` | [AK12](https://commons.wikimedia.org/wiki/File%3AAK-12-exhibition.jpg) | Original graphite cheek inset, offset raised seam, torn tally and scalloped magazine with a broad dark spine. |
| `sa58` | [DSA FAL SA58 side photograph](https://www.gun-tests.com/wp-content/uploads/2020/01/0509-DSA-FAL-SA58-SA58B21CM.pdf), [related variant](https://www.flickr.com/photos/beaty/4181387052) | Dark furniture and continuous stock silhouette; original vented shell, separate from Vz58. |
| `vz58` | [Vz58](https://weaponsystems.net/system/335-AA04%20-%20Vz%2058), [fixed-stock side photo](https://gunsamerica.com/digest/the-czech-vz-58/) | Split reddish furniture, dark rolled back and tapered solid stock; original resin fleck pattern. |
| `velociraptor` | [Velociraptor](https://gunsamerica.com/digest/aklys-defense-integrally-suppressed-ak/) | Exterior reference |
| `nl545` | [CGNL catalog p.12](https://cgnl.ru/upload/pdf/catalog_2025_4NEW.pdf#page=12) | Sand finish, black stock and amber magazine palette. Original two-tier vent pattern. |
| `mk47` | [Mk47](https://commons.wikimedia.org/wiki/File%3ACMMG_Mk47_Mutant.jpg) | Stitched canvas patch, twin leather bands and B-47 depot plate. The angled lower panel, three diagonal recesses and black ladder tread distinguish it from the AK12. Three magazine ribs sit under a faded inventory stripe. |
| `rd704` | [RD704 GT](https://theloadoutblog.com/2020/07/15/rifle-dynamics-releases-the-garand-thumb-rd-704-rifle/) | Pistol variant for exterior cues only; original rifle stock and shroud |
| `val` | [VAL](https://weaponsystems.net/system/373-AA04%20-%20AS%20Val) | Tubular stock and olive forearm; original overlapping canvas repair bands. |
| `ash12` | [ASh12](https://commons.wikimedia.org/wiki/File%3AShAK-12_battle_rifle.jpg) | Exterior reference |
| `sks` | [SKS](https://weaponsystems.net/system/1153-Simonov%20SKS) | Exterior reference; cherry stain and worn L-07 depot stamp are original art. |
| `op_sks` | [OP-SKS, 2012 exhibition](https://commons.wikimedia.org/wiki/File:ARMS_%26_Hunting_2012_exhibition_(473-18).jpg) | Identified OP-SKS exterior; the wrapped cheek pad and number 19 are original art. |
| `adar` | [ADAR](https://www.imfdb.org/wiki/File%3AADAR_2-15.jpg), [wood silhouette](https://gatdaily.com/articles/foreign-ars-a-market-bigger-than-youd-expect/) | Open walnut stock with a continuous lower sweep and recessed-looking inlay. Station A-03. |
| `tx15` | [TX15 DML, top rifle in Tyler Freel's test lineup](https://www.outdoorlife.com/guns/best-5-56-ammo/#:~:text=Primary%20test%20rifles), [TX family](https://www.lsarifles.com/products/) | Original open truss, ribbed cheek panel and staggered handguard, no preset optic. Station B-19. |
| `vepr_hunter` | [Vepr Hunter, Molot catalog p. 10](https://www.acp-waffen.de/downloads/Produktinformationen/Molot/Buechsenprospekt/Molot_Buechsen.pdf#page=10) | Hunter 30/06 variant; wood silhouette and metal contrast only. B-6 depot stamp is original art. |
| `vsk94` | [VSK94](https://commons.wikimedia.org/wiki/File%3A%D0%92%D0%B8%D0%BD%D1%82%D0%BE%D0%B2%D0%BA%D0%B0_%D0%92%D0%A1%D0%9A-94.jpg) | Exterior reference |
| `tkpd` | [TKPD](https://wikiwiki.jp/eft/TKPD%209.3x64%20carbine) | Game label only; no verified physical counterpart. Original open stock, stepped nose and olive side panels. |
| `svd` | [SVD](https://commons.wikimedia.org/wiki/File%3ASVD_rifle.jpg) | Open wood stock and long forearm; original cherry finish and rolled pad seam. |
| `svds` | [SVDS](https://weaponsystems.net/system/487-Dragunov%2BSVDS) | Folding stock silhouette and dark polymer furniture; original striped repair wrap. |
| `m21_sws` | [M21 SWS](https://commons.wikimedia.org/wiki/File%3ARifle_M21_3.jpg) | Exterior reference; sewn olive saddle, strap loops and C-21 tag are original field-station dressing. |
| `m1a` | [M1A](https://commons.wikimedia.org/wiki/Springfield_M1A) | Exterior reference; walnut checkering panel and enamel 04 inset are original station details. |
| `sr25` | [SR25](https://commons.wikimedia.org/wiki/File%3ASR-25_pic01.jpg) | Exterior reference |
| `rsass` | [RSASS](https://en.wikipedia.org/wiki/Remington_Semi_Automatic_Sniper_System) | Exterior reference |
| `vss` | [VSS](https://commons.wikimedia.org/wiki/File%3AAS_Val_and_VSS_Vintorez_at_Tula_State_Museum_of_Weapons.jpg) | Open walnut stock contrasted with dark forearm; original curved inlay and saddle stitches. |
| `mosin` | [Mosin](https://commons.wikimedia.org/wiki/File%3AMosin.jpg) | Walnut shader on both stock sections, narrow worn metal and small brass accents. No raised grain strips. |
| `m700` | [M700](https://commons.wikimedia.org/wiki/File%3ARemington_Model_700.JPG) | Rounded steel highlight, dark recessed ends and a short inventory mark over the molded stock. |
| `sv98` | [SV98](https://commons.wikimedia.org/wiki/File%3ASV-98_sniper_rifle_at_Interpolitex-2016_01.jpg) | Original green side panel, three dark insets and canvas inventory tag. |
| `dvl10` | [DVL10](https://commons.wikimedia.org/wiki/Category%3ADVL-10) | Paired rounded highlights and three diagonal marks on the pale shell. |
| `t5000` | [T5000](https://commons.wikimedia.org/wiki/Category%3AORSIS_T-5000) | Faceted stepped panel with short dark ribs and a narrow steel strip. |
| `vpo215` | [VPO215](https://firearmwiki.com/wiki/Molot_VPO-215_%22Gornostay%22) | Short olive inset with brass trim and dark segmented accents above the mottled stock. |
| `axmc` | [AXMC exterior sheet](https://tiradoresprecision.com/wp-content/uploads/2020/04/axmc_datasheet_uk.pdf) | Contrasting chassis, sand side plate, three horizontal dark recesses and original cheek and heel trim. |
| `ak50` | [Creator's cover photo](https://www.youtube.com/watch?v=gisbc8h1tAc), [finished AK-50 coverage](https://gunsamerica.com/digest/brandon-herreras-finished-ak-50/) | Silver fore-end and paired slot rows from the cover; original stock relief and stamped box silhouette |
| `rpk74` | [RPK-74](https://commons.wikimedia.org/wiki/File:Machine_Gun_RPK-74.jpg) | Laminate stain and dark 74 depot stamp. The separate magazine retains its own finish. |
| `rpk16` | [RPK16](https://commons.wikimedia.org/wiki/File%3ARPK-16_machine_gun_at_Military-technical_forum_ARMY-2016_04.jpg) | Exterior reference |
| `pkm` | [PKM](https://commons.wikimedia.org/wiki/File%3A7%2C62_KK_PKM.JPG) | Exterior reference |
| `m249` | [M249](https://cpeground.army.mil/Equipment/Equipment-Portfolio/PM-SL-Portfolio/M249-Squad-Automatic-Weapon/) | Exterior reference; original field pouch, no preset optic |
| `m60` | [M60](https://commons.wikimedia.org/wiki/File%3AM60_machine_gun_DA-ST-92-07295.jpg) | Exterior reference |
| `uk59l` | [UK59L](https://commons.wikimedia.org/wiki/File%3AKulomet_UK-L_vzor_59.jpg) | Exterior reference |
| `rpd` | [RPD](https://commons.wikimedia.org/wiki/File%3ARPD_Model_1943.png) | Cherry stain with dark 28 stamp. Contrast with the RPDN's walnut, stitched pad and boxed C-9 inventory mark. |
| `rpdn` | [RPDN variant discussion](https://www.imfdb.org/wiki/Escape_from_Tarkov/Machine_Guns#RPDN), [RPD family](https://commons.wikimedia.org/wiki/Category%3ARPD_in_Vietnamese_service) | Raised optic silhouette for comparison only. The game's low crest, padded stock and pierced sleeve are original. No built-in optic or claim of a verified reproduction. |
| `nsv` | [NSV](https://weaponsystems.net/system/954-BB03%20-%20NSV) | Exterior reference |
| `m2hb` | [M2HB](https://commons.wikimedia.org/wiki/File%3ABrowning_M2HB_USMC.jpg) | Exterior reference |
| `kpvt` | [BTR-80 KPVT photograph](https://commons.wikimedia.org/wiki/File:BTR-80_14.5mm_KPVT_machine_gun.jpg) | Long slot rhythm, faded olive cradle and flared front profile. Original sealed range prop. |
| `m240` | [M240](https://commons.wikimedia.org/wiki/Category%3AM240_machine_gun) | Exterior reference |
| `m242` | [M242](https://weaponsystems.net/system/524-25mm%2BBushmaster) | Exterior reference |
| `pkmt` | [PKTM exterior photo](https://www.defence21.com/en/node/3270), [PKT family](https://weaponsystems.net/system/609-PKT-16) | Related reference, not a verified PKMT identification. Plain sleeve, arched grip, negative space below the body and loose cable. Keep the requested catalog ID. |
| `m60d` | [M60D](https://commons.wikimedia.org/wiki/File%3AM60d-on-m23.jpg) | Archived art only. Spoked ring silhouette, stowed handle and pierced sleeve. |

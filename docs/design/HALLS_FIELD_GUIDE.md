# Service Halls | Field guide

**First trip:** Open `LD_ServiceHalls_Expedition` in UE 5.7 and use Play > Selected Viewport. From the yellow offices, press **R** for the station. Press **F** under the amber gate, collect the Receiving cache and press **B** once for Sump Gallery. Pick up the open case on the teal stand, then press **R** for Stable. Use **F** to extract and again at the personal locker to deposit. No gun or ticket is needed for that exit.

**Around corners:** Hold **Q** to lean left or **E** to lean right. Release to centre. Press **F** to interact. At a service ladder, face the rungs and hold **F** until the climb ends.

**Almond Water:** Open **I** away from a terminal. Right-click the water and choose **Drink**, or drag it onto the operator portrait. Keep the empty bottle in your pack and press **F** at the hub cooler to refill it. The [optional Level 37 visit](../technical/EXPEDITION_DEVELOPER_GUIDE.md#drink-and-refill) also accepts **F** while standing in water.

![Live case on the trolley at Sump Gallery](HALLS_Ration.png)

## What is worth opening?

**B** cycles the four named supply wings. The regular yellow cache and the open emergency case are separate searches, four metres apart. Approach the one you want and read the **F** prompt. A successful search removes the raised tag or the entire emergency case, not the stand. If the bundle will not fit, nothing is taken. Make room and retry. Cases restock on the next deployment.

| Wing in B order | Crude 9mm | Almond Water | Other contents | Optional threats on the approaches |
| --- | ---: | ---: | --- | --- |
| Sump Gallery | 2 | 1 | 1 scrap, 6 rifle rounds | Hound, Duller |
| Lost Parcel Bay | 5 | 2 | 1 battery, 2 scrap | Clump |
| Relay Choir | 4 | 2 | 2 batteries, 3 shells | Smiler |
| Condensate Court | 3 | 1 | 1 battery | Weaver, Mimic |

**Read the tags.** Thermos: Receiving or the Stores survival cabinet. Shield: Utilities security locker. Card: general salvage. Ticket: trade with the Turnstile using **I**. Regular caches still roll their usual loot, except the guaranteed Receiving bundle. A casing is not a live round. Five [armed supply cases](GUNS.md#find-and-resupply) below the yellow floor include matching ammunition. Deploy to use those weapons.

**The pack count includes loaded rounds.** An eight-round magazine and six reserves mean 14 total, not 22. Select **1** Survey Rifle, **2** Pipe Shotgun, **3** Sawed-Off or **4** Service Pistol, then load with **L**. Aim with right mouse, fire with left. Practice loans return automatically at the range boundary. Buy the field pistol at the Turnstile or find one rarely at Utilities. A hit can interrupt a threat without killing it. Save the round if you have an exit.

## Six detours

**H** cycles scanner targets in the order shown. The guide estimates a route to the den, not a moving enemy. **X** fits or removes a carried Field Light on a compatible weapon. **G** switches the beam. The HUD warns before contact even with audio muted; inventory inspection does not pause attacks. The short Stalker route, free exit and safe station work as before. No new monsters spawn in Level 0.

| Encounter | What to do |
| --- | --- |
| ![Hound](HALLS_Hound.png) | **Hound** / Face it and back away. It tracks you when you look away. |
| ![Clump](HALLS_Clump.png) | **Clump** / Stop moving and do not fire. Let the rush toward your last noise pass before moving again. |
| ![Duller](HALLS_Duller.png) | **Duller** / Get away from the scraping wall. The open side of this aisle is safe. |
| ![Smiler](HALLS_Smiler.png) | **Smiler** / Switch off the flashlight. The failed bank of ceiling strips is a landmark, not a light switch. |
| ![Weaver](HALLS_Weaver.png) | **Weaver** / Watch the ceiling and skirt the hanging bundles. Leave the footprint before the web drops. |
| ![Mimic](HALLS_Mimic.png) | **Mimic** / Back away from the distress lure. It is not a crew member or trade station. |

All seven views are unedited UE 5.7 Play In Editor captures without the HUD. These are original, rigid moving meshes with local behavior and coarse trace volumes. Warning cues reuse existing sounds; the Mimic's words are text, not recorded speech. No skeletal gait, open-world pursuit, monster drops or multiplayer replication is implied.

[Controls and repeatable test](../testing/V0_1_SMOKE_TEST.md) | [Floor atlas](SERVICE_HALLS_ATLAS.svg) | [Original entity research](../research/BACKROOMS_ENTITIES.md) | [Earlier supply audit](../research/FIELD_ROUTES.md)

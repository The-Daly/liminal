"""The same elapsed time must produce the same pose at any frame rate."""
from math import cos, radians, sin
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from expedition_viewmodel import HANDLING
from armory_catalog import CASE_CONTACTS, CURVED_CONTACTS, DRUM_CONTACTS, MAG_CONTACTS
from shot_motion import (motion, pistol_exchange, reload_pose, shell_hand, shell_pose, slide_travel, forearm_travel,
                         smoke_curl, smoke_profile, wisp, SHOTGUNS, TIMING)
from long_gun_view import FIXED_FEED
from armory_catalog import ANIMATED_ACTION, MODERN_ACTION
from shot_motion import handle_cycle, pistol_reach, round_exchange
from long_gun_view import PROFILES, loading, magazine_mesh, magazine_transform, pose


class ShotMotionTests(unittest.TestCase):
    def test_loose_round_hand_stays_low_between_passes(self):
        for item in FIXED_FEED:
            rest = PROFILES[item].support
            empty = round_exchange(.94, rest, pose_time=.5)
            self.assertEqual(empty, round_exchange(.06, rest, pose_time=.5))
            self.assertIsNone(empty[1])
            self.assertLess(empty[0][2], -25)
            pickup, prop = round_exchange(.18, rest, pose_time=.5)
            self.assertEqual(pickup, empty[0])
            self.assertIsNotNone(prop)
            self.assertEqual(round_exchange(.5, rest, pose_time=.5), round_exchange(.5, rest))

    def test_handle_contact_and_recovery(self):
        for key, origin in ANIMATED_ACTION.items():
            modern = key in MODERN_ACTION
            item = "weapon_ld_" + key
            rest = PROFILES[item].grip
            for fps in (30, 60, 144):
                samples = [handle_cycle(i/fps, origin, rest, modern=modern)
                           for i in range(int(fps*HANDLING[item].cycle)+2)]
                self.assertEqual(samples[0], (origin, 0., 0., rest))
                self.assertEqual(samples[-1], samples[0])
                self.assertLess(min(x for x, *_ in samples), origin-3)
                for x, angle, reach, palm in samples:
                    if x < origin:
                        self.assertEqual(reach, 1.)
                        self.assertGreater(palm[1], 4.)
                        self.assertAlmostEqual(palm[0], x-(.3 if modern else 1.4))
                        width, depth = (4.3, 3.1) if modern else (4.4, 2.9)
                        self.assertAlmostEqual(palm[2], width*sin(radians(angle))-depth*cos(radians(angle))-1.6)

    def test_fixed_feed_round_follows_hand_and_releases(self):
        self.assertEqual(FIXED_FEED, {item for item, p in PROFILES.items()
                                     if not magazine_mesh(p) and item not in SHOTGUNS})
        for item in FIXED_FEED:
            rest = PROFILES[item].support
            for frame in range(101):
                palm, prop = round_exchange(frame/100, rest)
                if frame in (0, 100):
                    self.assertEqual(palm, rest)
                if 18 <= frame < 66:
                    location, _ = prop
                    for a,b,offset in zip(location,palm,(-1.,4.6,2.5)):
                        self.assertAlmostEqual(a-b,offset)
                else:
                    self.assertIsNone(prop)

    def test_grip_motion_follows_kick_and_returns_to_rest(self):
        for item in SHOTGUNS:
            for fps in (30,60,120,240):
                samples = [forearm_travel(item,i/fps) for i in range(fps)]
                self.assertEqual(samples[1], 0)
                self.assertGreater(max(samples), 2.5)
                self.assertEqual(samples[fps//2], 0)
                self.assertLess(max(abs(a-b) for a,b in zip(samples,samples[1:])), 1.5)
        self.assertEqual(forearm_travel("weapon_survey_rifle", .15), 0)

    def test_slide_travel_is_bounded_and_recovers_at_every_frame_rate(self):
        for fps in (30,60,120,144,240):
            samples = [slide_travel(i/fps) for i in range(fps//5)]
            self.assertEqual(samples[0], 0)
            self.assertEqual(samples[-1], 0)
            self.assertTrue(3 <= max(samples) <= 3.1)
            peak = samples.index(max(samples))
            self.assertEqual(samples[:peak], sorted(samples[:peak]))
            self.assertEqual(samples[peak:], sorted(samples[peak:], reverse=True))

    def test_rear_feed_clears_grip_and_returns_to_contact(self):
        for key in ("aug_a3", "ash12", "mdr"):
            profile = PROFILES["weapon_ld_"+key]
            idle, _ = pose(profile, "None", 0., 0., 0.)
            raised, _ = pose(profile, "None", 0., 0., .84)
            self.assertGreater(raised[0] - idle[0], 15.)
            _, passing = loading(profile, .5, 0.)
            _, seated = loading(profile, 1., 0.)
            self.assertLess(passing[1], -9.)
            self.assertEqual(seated[1], profile.support[1])
            self.assertLess(seated[0], profile.grip[0])

    def test_shell_rotates_about_the_moving_hand(self):
        for key, (x, z) in MAG_CONTACTS.items():
            profile = PROFILES["weapon_ld_"+key]
            for step in range(101):
                drop, palm = loading(profile, 1., step/100)
                (dx, dy, dz), tilt = magazine_transform(profile, drop)
                self.assertEqual(tilt > 0., key in CURVED_CONTACTS and step > 0)
                if key in CASE_CONTACTS:
                    self.assertEqual(tilt < 0., drop > 3.)
                    self.assertGreaterEqual(tilt, -9.)
                else:
                    self.assertEqual(tilt < 0., key in DRUM_CONTACTS and step > 0)
                if key in CASE_CONTACTS or key in DRUM_CONTACTS:
                    self.assertLessEqual(palm[1], -5.)
                c, s = cos(radians(tilt)), sin(radians(tilt))
                self.assertAlmostEqual(dx+x*c-z*s, palm[0])
                self.assertAlmostEqual(dz+x*s+z*c, palm[2])
                self.assertEqual(dy, 0.)

    def test_shell_follows_palm_and_clears_after_release(self):
        for item in SHOTGUNS:
            profile = PROFILES[item]
            for frame in range(101):
                t = frame/100
                _, reach, insert = reload_pose(item,t)
                _, base = loading(profile, reach, insert)
                palm = shell_hand(item,t,base)
                prop = shell_pose(item,t,palm)
                if 25 <= frame < 65:
                    location, _ = prop
                    self.assertAlmostEqual(location[0]-palm[0],1.)
                    self.assertAlmostEqual(location[1]-palm[1],-2.)
                    if frame == 64:
                        self.assertGreater(location[2], -3.1)
                else:
                    self.assertIsNone(prop)
                if frame in (0,100):
                    self.assertEqual(palm,profile.support)

    def test_pistol_exchange_keeps_contact_until_seated(self):
        self.assertEqual(pistol_exchange(0), pistol_exchange(1))
        self.assertEqual(pistol_exchange(.68)[0], pistol_exchange(0)[0])
        self.assertLess(pistol_exchange(.43)[0][2], -24.3)
        for frame in range(26,69):
            top, palm = pistol_exchange(frame/100)
            self.assertAlmostEqual(top[2]-palm[2],10.1)

    def test_pistol_hand_returns_without_leaving_the_grip_area(self):
        from math import dist
        rest = pistol_exchange(0)[1]
        for fps in (30, 60, 144):
            previous = rest
            for frame in range(fps+1):
                t = frame/fps
                mag, palm = pistol_exchange(t)
                self.assertLess(dist(previous, palm), 110/fps)
                if pistol_reach(t) < 1:
                    self.assertEqual(mag, pistol_exchange(0)[0])
                    self.assertLess(dist(rest, palm), 13)
                previous = palm
            self.assertEqual(previous, rest)

    def test_reload_tracks_recover_and_insert_stays_in_hand(self):
        for item in HANDLING:
            frames = [reload_pose(item,i/100) for i in range(101)]
            self.assertEqual(frames[0], (0.,0.,0.))
            self.assertEqual(frames[-1], frames[0])
            self.assertGreater(frames[50][0], .4)
            for previous, current in zip(frames,frames[1:]):
                self.assertLess(max(abs(a-b) for a,b in zip(previous,current)), .13)
                _, reach, insert = current
                if insert:
                    px, pz = ((3.5, -14.) if item == "weapon_survey_rifle" else
                              MAG_CONTACTS[item.removeprefix("weapon_ld_")])
                    self.assertEqual(reach,1.)
                    drop, palm = loading(PROFILES[item],reach,insert)
                    self.assertAlmostEqual(palm[0],px)
                    self.assertAlmostEqual(palm[2]+drop,pz)
        self.assertEqual(reload_pose("weapon_survey_rifle",.5)[2],1.)

    def test_all_usable_items_recover(self):
        self.assertEqual(set(TIMING),set(HANDLING))
        for key, (duration, _, _) in TIMING.items():
            with self.subTest(key=key):
                frames = [motion(key,duration*i/100,0.,1) for i in range(101)]
                self.assertLess(max(range(101),key=lambda i:frames[i][0]),
                                max(range(101),key=lambda i:frames[i][1]))
                self.assertLess(min(f[1] for f in frames),0.)
                self.assertEqual(frames[-1],(0.,0.,0.))
                self.assertLess(motion(key,duration*.24,1.,1)[1],frames[24][1])
                self.assertNotEqual(motion(key,duration*.24,0.,2)[2],frames[24][2])

    def test_follow_up_shots_keep_only_the_unfinished_recovery(self):
        for item, handling in HANDLING.items():
            cycle = handling.cycle
            duration = TIMING[item][0]
            self.assertLessEqual(duration, 2*cycle)
            previous = motion(item, cycle, 0., 1)
            first = motion(item, 0., 0., 2)
            self.assertEqual(motion(item, 0., 0., 2, cycle),
                             tuple(a+b for a,b in zip(previous, first)))
            self.assertEqual(motion(item, duration, 0., 2, cycle), (0.,0.,0.))

    def test_curl_is_bounded_and_changes_direction(self):
        for trailing in (True,False):
            self.assertEqual(smoke_curl(0,trailing), 0.)
            self.assertEqual(smoke_curl(1,trailing), 0.)
            self.assertLess(smoke_curl(.25,trailing)*smoke_curl(.75,trailing), 0.)
            self.assertLess(max(abs(smoke_curl(i/60,trailing)) for i in range(61)), 3.)
        self.assertLess(smoke_curl(.25,True)*smoke_curl(.25,False), 0.)

    def test_smoke_stays_light_and_clears(self):
        for item in HANDLING:
            life, hip = smoke_profile(item, False, 0.)
            aimed = smoke_profile(item, False, 1.)[1]
            quiet_life, quiet = smoke_profile(item, True, 1.)
            self.assertTrue(0 < quiet < aimed < hip < .3)
            self.assertTrue(0 < quiet_life < life < .61)

    def test_smoke_strands_separate_then_fade_without_popping(self):
        for trailing in (True,False):
            frames = [wisp(i/60,trailing) for i in range(61)]
            self.assertEqual(frames[0][:2], (0.,0.))
            self.assertEqual(frames[0][-1], 1.)
            self.assertEqual(frames[-1][-1], 0.)
            for a,b in zip(frames,frames[1:]):
                self.assertLessEqual(a[-1]-b[-1], .03)
                self.assertGreaterEqual(a[-1],b[-1])
                self.assertGreater(b[1],a[1])
        self.assertLess(wisp(.4,True)[1],wisp(.4,False)[1])

    def test_sample_rate(self):
        for item in TIMING:
            for fps in (30,60,120):
                age = sum([1/fps]*(fps//10))
                for actual, expected in zip(motion(item,age,.5,3),motion(item,.1,.5,3)):
                    self.assertAlmostEqual(actual,expected)

"""Bench hit geometry, camera and carried-only choices without an editor."""
import sys
from itertools import product
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from armory_layout import CENTER_Y, MOUNTS, REST_Y, assembly_label, choices, combined_bounds, contains, framing, leader_elbow, preview_parts, project, sockets
from expedition_run import ExpeditionRun
from armory_layout import assembly_span, detail_pan, far_side, mount_effect, pin_at, rotate_local, scale_bar, selector_positions, socket_effect
from long_gun_view import PROFILES, pose
from field_attachments import DRIFT, HUSH, LIGHT, REFLEX, SCOPE


class ArmoryLayoutTests(unittest.TestCase):
    def test_leaders_clear_neighbour_dropdown_on_both_faces(self):
        for yaw, rows in product((90,270), (0,1,2)):
            positions = selector_positions(MOUNTS,yaw)
            for mount, other in product(positions.values(), repeat=2):
                elbow = leader_elbow(mount,80,rows)
                x,y,w,h = other.row(80,rows-1) if rows else other.selector(80)
                self.assertGreater(elbow,y+h)
                if rows:
                    self.assertFalse(x-4 <= mount.x <= x+w+4)

    def test_detail_drag_tracks_rotated_bounds_and_keeps_pixel_delta(self):
        boxes = [((0,0,0), (50,4,12))]
        for yaw, roll in product((0,90,180,270), (-90,0,90)):
            self.assertEqual(detail_pan(boxes, (0,0,0), yaw, roll, 155, (24,-16)), (24,-16))
            x, y = detail_pan(boxes, (0,0,0), yaw, roll, 155, (9999,-9999))
            self.assertAlmostEqual(x, 16.8 * (50 if yaw % 180 else 12 if roll else 4))
            self.assertAlmostEqual(y, -16.8 * (4 if roll else 12))

    def test_turntable_keeps_magazine_and_alternate_optics_inside_visible_area(self):
        boxes = [((0,0,0),(52,4,6)), ((10,0,-15),(6,2,13)),
                 ((-7,0,11),(14,3,6)), ((-2,0,8),(4,3,3))]
        pivot, _ = combined_bounds(boxes)
        for yaw, roll, clean in product(range(0,360,15), range(-90,91,15), (False,True)):
            span = assembly_span(boxes,pivot,yaw,roll,clean)
            for center, half in boxes:
                for signs in product((-1,1),repeat=3):
                    point = tuple(c+s*h for c,s,h in zip(center,signs,half))
                    x,y = project(point,pivot,yaw,span,False,roll,clean=clean)
                    self.assertLessEqual(abs(x),791)
                    self.assertGreaterEqual(y,-335 if clean else -209)
                    self.assertLessEqual(y,265)
        self.assertLess(assembly_span(boxes,pivot,270,0,True),
                        assembly_span(boxes,pivot,270,0,False))

    def test_open_list_clears_attachment_and_leaves_leader_lane(self):
        boxes = [((0,0,0),(57,4,9)), ((-8,0,13),(16,4,5)), ((60,0,0),(10,3,3))]
        for rows, zoom in product((1,2), (False,True)):
            visible = boxes[1:2] if zoom else boxes
            pivot, _ = combined_bounds(visible)
            for mount in MOUNTS:
                x, y, w, h = mount.row(80, rows-1)
                self.assertGreater(x, mount.x+40)
                self.assertLess(x+w, 840)
            for yaw, roll in product(range(0,360,15), range(-90,91,15)):
                span = assembly_span(visible,pivot,yaw,roll,False,rows) * (1.55 if zoom else 1)
                for center, half in visible:
                    for signs in product((-1,1),repeat=3):
                        point = tuple(c+s*h for c,s,h in zip(center,signs,half))
                        px, py = project(point,pivot,yaw,span,zoom,roll,rows=rows)
                        self.assertGreater(py, y+h+20)
                        self.assertLess(py, 265)
                        self.assertLess(abs(px), 791)

    def test_closeup_contains_both_muzzle_options_in_either_order(self):
        boxes = [((42,0,0),(4,2,2)), ((51,0,0),(13,2,2))]
        center, half = combined_bounds(boxes)
        self.assertEqual((center,half), combined_bounds(boxes[::-1]))
        _, span = framing((0,0,0),155,center,half)
        for yaw in (90,270):
            for x in (38,64):
                self.assertLess(abs(project((x,0,0),center,yaw,span,True)[0]), 820)

    def test_scale_matches_centre_plane_at_both_zoom_settings(self):
        for span in (26, 52.7, 81, 145, 213):
            for zoom in (False, True):
                label, pixels = scale_bar(span, zoom)
                distance = float(label.split()[0])
                self.assertLessEqual(pixels, 220)
                self.assertGreater(pixels, 70)
                for yaw in (-90, 90):
                    x, _ = project((distance,0,0), (0,0,0), yaw, span, zoom)
                    self.assertAlmostEqual(abs(x), pixels)

    def test_light_marker_only_hidden_behind_the_body(self):
        optic, muzzle, light = MOUNTS
        for angle in (15, 90, 165, 450):
            self.assertTrue(far_side(light, angle, -60))
            self.assertFalse(far_side(light, angle + 180, 45))
            for mount in (optic, muzzle, None):
                self.assertFalse(far_side(mount, angle, 0))
        for yaw, tilt in ((0, 0), (180, 0), (90, 90), (90, -90)):
            self.assertFalse(far_side(light, yaw, tilt))

    def test_top_and_underside_views_preserve_mount_alignment(self):
        for tilt in (-90, -45, 0, 45, 90):
            self.assertEqual(project((3,2,1),(3,2,1),35,80,True,tilt), (0,CENTER_Y))
        x,y,z = rotate_local((2,3,4), -90, 90)
        self.assertAlmostEqual(x, 4)
        self.assertAlmostEqual(y, -2)
        self.assertAlmostEqual(z, -3)
        self.assertAlmostEqual(project((0,0,4),(0,0,0),-90,80,True,90)[1], CENTER_Y)

    def test_dropdown_matches_installed_effect_with_other_mounts_filled(self):
        optic, muzzle, light = MOUNTS
        for sight in (SCOPE, REFLEX):
            for tip in (DRIFT, HUSH):
                parts = (sight, tip, LIGHT)
                for mount, part in zip((optic, muzzle, light), parts):
                    self.assertEqual(socket_effect(mount, (part,)), mount_effect(mount, parts, parts))

    def test_reverse_columns_follow_weapon_and_keep_click_targets(self):
        optic, muzzle, light = MOUNTS
        for mounts in (MOUNTS, (optic, muzzle), (muzzle, light), (optic,), ()):
            for yaw in (-90, 270, 90, 450):
                positions = selector_positions(mounts, yaw)
                for mount, place in positions.items():
                    self.assertEqual(place.key, mount.key)
                    self.assertTrue(contains(place.selector(80), (place.x, place.y)))
                    self.assertTrue(contains(place.row(80, 0), (place.x+80, place.y+60)))
                    self.assertFalse(contains(place.row(80, 0), (place.x, place.y+60)))
                order = sorted(mounts, key=lambda m: positions[m].x)
                self.assertEqual(order, sorted(mounts, key=lambda m: m.x, reverse=yaw%360==90))

    def test_click_nearest_drawn_pin_inside_stage(self):
        optic, muzzle, light = MOUNTS
        pins = {optic: (0,0), muzzle: (15,5), light: (0,269)}
        self.assertIs(pin_at(pins,(13,4)), muzzle)
        self.assertIs(pin_at(pins,(-19,0)), optic)
        self.assertIsNone(pin_at(pins,(0,285)))
        self.assertIsNone(pin_at(pins,(50,0)))
        self.assertIsNone(pin_at({},(0,0)))

    def test_preview_matches_visual_lift_and_optic_zoom(self):
        optic, muzzle, light = MOUNTS
        self.assertEqual(mount_effect(optic,(REFLEX,),(SCOPE,)), "1.45x ADS   >   2.30x ADS")
        self.assertEqual(mount_effect(muzzle,(HUSH,),(DRIFT,)),
                         "Low smoke / no flash   >   80% visual lift")
        self.assertEqual(mount_effect(light,(LIGHT,),()), "Weapon light   >   Hand light")
        for profile in PROFILES.values():
            def shot(tip, kick=.17):
                return pose(profile,"None",1.,kick,0.,tip=tip)
            base, drift = shot(None), shot("Drift")
            self.assertEqual(shot(None,0.), shot("Drift",0.))
            self.assertEqual(base, shot("Hush"))
            self.assertEqual(base[0][:2], drift[0][:2])
            self.assertAlmostEqual(drift[1][0], base[1][0]*.8)
            self.assertGreater(base[1][0],0.)

    def test_dynamic_cell_and_row_hit_areas(self):
        for edge in range(40,81):
            for m in MOUNTS:
                self.assertTrue(contains(m.selector(edge), (m.x,m.y)))
                x,y,w,h = m.selector(edge)
                self.assertEqual(h, edge)
                self.assertTrue(contains(m.selector(edge),(m.x+edge/2+284,m.y)))
                self.assertFalse(contains(m.selector(edge), (x+w,y)))
                for row in range(2):
                    a,b,r,t = m.row(edge,row)
                    self.assertGreater(b,y+h)
                    for test in ((a,b),(a+r-1,b+t-1)):
                        self.assertFalse(any(contains(other.selector(edge),test) for other in MOUNTS))
                        self.assertTrue(contains(m.row(edge,row),test))
                        self.assertFalse(contains(m.row(edge,1-row),test))

    def test_options_match_pack_not_stash(self):
        with tempfile.TemporaryDirectory() as folder:
            run = ExpeditionRun(Path(folder)/"armory.json")
            run.in_office = True
            rifle = "weapon_survey_rifle"
            optic,muzzle,light = sockets(rifle)
            add = run._inventory.carried.add_item
            for part in (rifle,REFLEX,HUSH,DRIFT):
                add(run._registry,part)
            run._inventory.personal.add_item(run._registry,SCOPE)
            self.assertEqual(choices(run,rifle,optic),(REFLEX,))
            self.assertEqual(choices(run,rifle,light),())
            self.assertEqual(choices(run,rifle,muzzle),(HUSH,DRIFT))
            self.assertEqual(sockets("weapon_service_pistol"),())
            self.assertEqual(sockets("weapon_sawed_off"),(light,))
            add(run._registry,LIGHT)
            add(run._registry,SCOPE)
            self.assertEqual(choices(run,rifle,optic),(REFLEX,SCOPE))
            fitted = (REFLEX,LIGHT)
            self.assertEqual(preview_parts(run,fitted,SCOPE),(LIGHT,SCOPE))
            self.assertEqual(preview_parts(run,fitted,REFLEX),(LIGHT,))
            self.assertEqual(assembly_label(run._registry,rifle,fitted,(LIGHT,),3),
                             "3.52 KG  (-0.16)     /     1 OF 3 MOUNTS USED")
            self.assertEqual(assembly_label(run._registry,rifle,fitted,(LIGHT,SCOPE),3),
                             "3.94 KG  (+0.26)     /     2 OF 3 MOUNTS USED")
            self.assertEqual(preview_parts(run,fitted,None),fitted)
            self.assertFalse(run.fitted_count(SCOPE))
            self.assertEqual(choices(run,"weapon_pipe_shotgun",optic),(REFLEX,))
            self.assertEqual(choices(run,"weapon_pipe_shotgun",muzzle),())
            self.assertEqual(choices(run,"weapon_sawed_off",light),(LIGHT,))

    def test_focused_mount_stays_on_screen_through_full_rotation(self):
        pivot = (0,0,-6)
        self.assertEqual(framing(pivot, 170), (pivot,170))
        for point in ((74,0,0),(-5,0,6),(22,-3,0)):
            center, span = framing(pivot, 170, point)
            self.assertLessEqual(span/1.55,65)
            for yaw in range(0,360,15):
                self.assertEqual(project(point,center,yaw,span,True),(0,CENTER_Y))

    def test_detail_zoom_tracks_part_size_without_cropping_tall_optics(self):
        pivot, part = (0,0,0), (34,0,5)
        _, empty = framing(pivot,160,part)
        center, compact = framing(pivot,160,part,(3,2,2))
        self.assertEqual(center,part)
        self.assertLess(compact,empty)
        self.assertEqual(compact,framing(pivot,160,part,(2,3,2))[1])
        self.assertGreater(framing(pivot,160,part,(14,2,2))[1],compact)
        self.assertGreater(framing(pivot,160,part,(3,2,6))[1],compact)

    def test_leaders_follow_pivot_rotation_and_zoom(self):
        pivot = (5,0,-8)
        for yaw in (-90,0,90,180,270):
            self.assertEqual(project(pivot,pivot,yaw,100,False),(0,CENTER_Y+REST_Y))
            self.assertEqual(project(pivot,pivot,yaw,100,True),(0,CENTER_Y))
        end = (45,0,0)
        left,y = project(end,pivot,-90,100,False)
        right,_ = project(end,pivot,90,100,False)
        self.assertAlmostEqual(left,-right)
        self.assertLess(left,0)
        self.assertLess(y,CENTER_Y)
        self.assertAlmostEqual(project(end,pivot,270,100,True)[0],left*1.55)

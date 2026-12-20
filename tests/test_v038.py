"""v0.3.8: six zoom levels (adds 1680x1260), starting at the whole screen,
negotiated with MAC84 v0.3.8's "|Z6" greeting. Mouse acceleration lives on the
calculator and is tested in test_calculator.c."""
import contextlib
import io
from pathlib import Path
import re
import unittest

from PIL import Image

from test_bridge import FakeSerial, DummyScreen
import mac84_bridge as mb

ROOT = Path(mb.__file__).resolve().parents[1]
DESKTOP = (2880, 1800)   # a Retina MacBook's main display, in pixels


class SixLevelTests(unittest.TestCase):
    def setUp(self):
        mb.ZOOM_MODES = mb.ZOOM_MODES_FIVE   # a fresh bridge
        self.session = mb.ViewSession(DummyScreen(Image.new('RGB', DESKTOP, 'white')))

    tearDown = setUp

    def greet(self, message):
        wire, out = FakeSerial(), io.StringIO()
        with contextlib.redirect_stdout(out):
            mb.parse_request(wire, self.session, None, message, 0)
        return bytes(wire.sent), out.getvalue()

    def test_v038_greeting_gets_six_levels_from_the_whole_screen(self):
        reply, log = self.greet('@M84|5|0.3.8|Z6')
        self.assertEqual(reply, b'@M84READY|5|Z6|0\n')
        self.assertEqual(mb.ZOOM_MODES, mb.ZOOM_MODES_SIX)
        self.assertEqual(mb.ZOOM_MODES[1], (1680, 1260))
        self.assertEqual(self.session.zoom, 0)
        self.assertIsNone(mb.ZOOM_MODES[self.session.zoom])
        self.assertIn('6 zoom levels, starting at the whole screen', log)
        self.assertNotIn('Update available', log)
        self.assertNotIn('WARNING', log)

    def test_older_calculator_keeps_five_levels_and_hears_about_the_update(self):
        for version in ('0.3.6', '0.3.7'):
            with self.subTest(version=version):
                self.setUp()
                reply, log = self.greet(f'@M84|5|{version}')
                self.assertEqual(reply, b'@M84READY|5\n')   # what v0.3.7 sent
                self.assertEqual(mb.ZOOM_MODES, mb.ZOOM_MODES_FIVE)
                self.assertEqual(mb.ZOOM_MODES[self.session.zoom], (960, 720))
                self.assertIn('5 zoom levels, starting at 960x720; no mouse acceleration', log)
                self.assertIn('Update available', log)
                self.assertNotIn('WARNING', log)

    def test_pre_packed_greetings_are_answered_as_before(self):
        for greeting, expected in (('@M84|4', b'@M84READY|4\n'), ('@M84', b'@M84READY\n')):
            with self.subTest(greeting=greeting):
                self.setUp()
                reply, _ = self.greet(greeting)
                self.assertEqual(reply, expected)
                self.assertEqual(mb.ZOOM_MODES, mb.ZOOM_MODES_FIVE)

    def test_zoom_steps_through_1680_and_stops_at_320(self):
        self.greet('@M84|5|0.3.8|Z6')
        self.session.render()                       # sets the whole-screen geometry
        crops = []
        for _ in range(7):                          # one more than there are levels
            mb.parse_request(FakeSerial(), self.session, None, 'Z|+|160|120', 0)
            self.session.render()
            geo = self.session.current_geometry
            crops.append((geo.crop_w, geo.crop_h))
        self.assertEqual(crops[:5], [(1680, 1260), (960, 720), (640, 480), (480, 360), (320, 240)])
        self.assertEqual(crops[5:], [(320, 240)] * 2)
        self.assertEqual(self.session.zoom, 5)
        for _ in range(7):
            mb.parse_request(FakeSerial(), self.session, None, 'Z|-|160|120', 0)
        self.assertEqual(self.session.zoom, 0)

    def test_1680_fits_a_smaller_display(self):
        mb.ZOOM_MODES = mb.ZOOM_MODES_SIX
        geo = mb.layout(1440, 900, 1, 720, 450)
        self.assertEqual((geo.crop_w, geo.crop_h), (1200, 900))   # 4:3, inside the screen
        self.assertEqual((geo.crop_x, geo.crop_y), (120, 0))

    def test_switching_back_to_five_levels_maps_1680_to_960(self):
        self.greet('@M84|5|0.3.8|Z6')
        self.session.zoom = 1                       # 1680x1260
        self.greet('@M84|5|0.3.6')
        self.assertEqual(mb.ZOOM_MODES[self.session.zoom], (960, 720))


class CalculatorProgramTests(unittest.TestCase):
    """The calculator source, the compiled program and the bridge agree."""

    def test_versions_and_greeting_match(self):
        source = (ROOT / 'calculator' / 'src' / 'main.c').read_text()
        version = re.search(r'#define MAC84_VERSION "([^"]+)"', source).group(1)
        self.assertEqual(version, mb.CURRENT_CALCULATOR)
        self.assertIn(version, mb.COMPATIBLE_CALCULATORS)
        self.assertIn('#define GREETING "@M84|5|" MAC84_VERSION "|Z6\\n"', source)
        self.assertIn('"@M84READY|5|Z6|", 15', source)
        # Six step sizes, one per bridge level.
        steps6 = re.search(r'steps6\[(\d)\]', source).group(1)
        self.assertEqual(int(steps6), len(mb.ZOOM_MODES_SIX))

    def test_compiled_program_is_the_v038_build(self):
        program = (ROOT / 'calculator' / 'bin' / 'MAC84.8xp').read_bytes()
        self.assertIn(f'@M84|5|{mb.CURRENT_CALCULATOR}|Z6'.encode(), program)
        self.assertIn(f'MAC84 v{mb.CURRENT_CALCULATOR}'.encode(), program)


class TahoeSettingsTests(unittest.TestCase):
    """macOS Tahoe (26) moved Reduce motion and Prefer non-blinking cursor
    from Accessibility > Display to Accessibility > Motion; v0.3.7 skipped
    both switches on anything but macOS 15."""

    def test_switch_page_follows_the_macos_version(self):
        import mac_accessibility as ma
        self.assertEqual(ma.macos_major('15.3.1'), 15)
        self.assertEqual(ma.macos_major('26.7.3'), 26)
        self.assertEqual(ma.macos_major(''), 0)
        self.assertTrue(ma.switches_pane(15).endswith('?Seeing_Display'))
        self.assertTrue(ma.switches_pane(26).endswith('?Motion'))

    def test_tahoe_and_sequoia_both_get_the_switches(self):
        from unittest.mock import patch
        import mac_settings as ms
        for version, supported in (('15.3.1', True), ('26.7.3', True), ('14.7', False)):
            with self.subTest(version=version), \
                    patch('platform.system', return_value='Darwin'), \
                    patch('platform.mac_ver', return_value=(version, ('', '', ''), '')):
                self.assertEqual(ms._supports_ui(), supported)


if __name__ == '__main__':
    unittest.main()

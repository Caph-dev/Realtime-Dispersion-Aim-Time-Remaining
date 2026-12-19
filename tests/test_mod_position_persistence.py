import importlib.util
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace


REPO_ROOT = os.path.dirname(os.path.dirname(__file__))
MODULE_PATH = os.path.join(
    REPO_ROOT,
    'python',
    'gui',
    'mods',
    'mod_caphhh_current_acc_and_aim_time.py',
)


def load_mod_module():
    temp_dir = tempfile.TemporaryDirectory()
    old_cwd = os.getcwd()
    os.chdir(temp_dir.name)
    try:
        spec = importlib.util.spec_from_file_location('test_mod_under_test', MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.CONFIG_RELATIVE_PATH = os.path.join(temp_dir.name, module.CONFIG_RELATIVE_PATH)
        module.LEGACY_CONFIG_RELATIVE_PATHS = tuple(
            os.path.join(temp_dir.name, path) for path in module.LEGACY_CONFIG_RELATIVE_PATHS
        )
    finally:
        os.chdir(old_cwd)
    return module, temp_dir


class _FakeModsSettingsApi(object):
    def __init__(self, saved_settings=None):
        self.saved_settings = saved_settings
        self.callbacks = []
        self.templates = []

    def getModSettings(self, mod_id, template):
        self.templates.append((mod_id, template))
        return self.saved_settings

    def registerCallback(self, mod_id, callback):
        self.callbacks.append((mod_id, callback))

    def setModTemplate(self, mod_id, template, callback):
        self.templates.append((mod_id, template))
        self.callbacks.append((mod_id, callback))
        return None


class _FakeRenderer(object):
    def __init__(self):
        self.destroy_calls = 0
        self.update_calls = []

    def destroy(self):
        self.destroy_calls += 1

    def update(self, dispersion, aim_time_remaining):
        self.update_calls.append((dispersion, aim_time_remaining))

    def ensure(self):
        pass

    def hide(self):
        pass

    def apply_settings(self):
        pass


class _FakeBigWorld(object):
    def __init__(self, player):
        self._player = player

    def player(self):
        return self._player

    def time(self):
        return 1.0


class _FakeAvatar(object):
    def __init__(self, vehicle_id=7, alive=True):
        self.playerVehicleID = vehicle_id
        self.isVehicleAlive = alive


class _FakeGun(object):
    def __init__(self, shot_dispersion_angle):
        self.shotDispersionAngle = shot_dispersion_angle


class _FakeVehicleDescriptor(object):
    def __init__(self, shot_dispersion_angle):
        self.gun = _FakeGun(shot_dispersion_angle)


class PositionPersistenceTests(unittest.TestCase):
    def test_default_offsets_start_centered(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        self.assertEqual(module.DEFAULT_SETTINGS['offset_x'], 0.0)
        self.assertEqual(module.DEFAULT_SETTINGS['offset_y'], 0.0)
        self.assertEqual(module.DEFAULT_SETTINGS['offset_x_arcade'], 0.0)
        self.assertEqual(module.DEFAULT_SETTINGS['offset_y_arcade'], 0.0)
        self.assertEqual(module.DEFAULT_SETTINGS['offset_x_sniper'], 0.0)
        self.assertEqual(module.DEFAULT_SETTINGS['offset_y_sniper'], 0.0)

    def test_arty_inherits_arcade_once_and_keeps_explicit_zero(self):
        m, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        m.SETTINGS = m.sanitize_settings(dict(offset_x_arcade=0.2, offset_y_arcade=-0.1, offset_x_sniper=0.3))
        m._set_active_offsets(-0.2, 0.4)
        m.save_config()
        m.load_config()
        self.assertEqual((m.SETTINGS['offset_x_arty'], m.SETTINGS['offset_y_arty']), (0.2, -0.1))
        self.assertEqual((m.SETTINGS['offset_x'], m.SETTINGS['offset_y']), (-0.2, 0.4))
        s = m.sanitize_settings(dict(offset_x=0.3, offset_y=-0.2, offset_y_arty=0))
        self.assertEqual((s['offset_x_arty'], s['offset_y_arty']), (0.3, 0.0))
        s = m.sanitize_settings(dict(offset_x_arty=-2, offset_y_arty='bad', offset_y_arcade=0.1))
        self.assertEqual((s['offset_x_arty'], s['offset_y_arty']), (-0.5, 0.1))

    def test_settings_change_callback_ignores_position_fields(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        module.SETTINGS = module.sanitize_settings({
            'offset_x_arcade': 0.18,
            'offset_y_arcade': -0.09,
            'offset_x_sniper': 0.11,
            'offset_y_sniper': -0.07,
            'font_size': 24.0,
        })

        module.on_settings_changed(module.MOD_ID, {
            'offset_x_arcade': 0.33,
            'offset_y_arcade': 0.22,
            'font_size': 31.0,
        })

        self.assertEqual(module.SETTINGS['font_size'], 31.0)
        self.assertEqual(module.SETTINGS['offset_x_arcade'], 0.18)
        self.assertEqual(module.SETTINGS['offset_y_arcade'], -0.09)
        self.assertEqual(module.SETTINGS['offset_x_sniper'], 0.11)
        self.assertEqual(module.SETTINGS['offset_y_sniper'], -0.07)

    def test_register_mod_settings_preserves_dragged_offsets(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        module.SETTINGS = module.sanitize_settings({
            'offset_x_arcade': 0.14,
            'offset_y_arcade': -0.06,
            'offset_x_sniper': 0.09,
            'offset_y_sniper': -0.04,
            'font_size': 24.0,
        })
        module.templates = object()
        module.build_settings_template = lambda: {'enabled': True}
        module.g_modsSettingsApi = _FakeModsSettingsApi({
            'offset_x_arcade': 0.02,
            'offset_y_arcade': 0.03,
            'offset_x_sniper': 0.04,
            'offset_y_sniper': 0.05,
            'font_size': 28.0,
        })

        module.register_mod_settings()

        self.assertEqual(module.SETTINGS['font_size'], 28.0)
        self.assertEqual(module.SETTINGS['offset_x_arcade'], 0.14)
        self.assertEqual(module.SETTINGS['offset_y_arcade'], -0.06)
        self.assertEqual(module.SETTINGS['offset_x_sniper'], 0.09)
        self.assertEqual(module.SETTINGS['offset_y_sniper'], -0.04)

    def test_settings_template_hides_position_controls(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        def fake_control(_title, variable_name, *_args, **_kwargs):
            return {'varName': variable_name}

        module.make_checkbox = fake_control
        module.make_option_dropdown = fake_control
        module.make_mods_color_choice = fake_control
        module.make_mods_slider_dict = fake_control
        module.make_mods_checkbox_dict = fake_control

        template = module.build_settings_template()
        variable_names = [control['varName'] for control in template['column1'] + template['column2']]

        self.assertNotIn('enabled', variable_names)
        self.assertEqual(variable_names.count('disable_dragging'), 1)
        self.assertNotIn('offset_x_arcade', variable_names)
        self.assertNotIn('offset_y_arcade', variable_names)
        self.assertNotIn('offset_x_sniper', variable_names)
        self.assertNotIn('offset_y_sniper', variable_names)
        self.assertNotIn('offset_x_arty', variable_names)
        self.assertNotIn('offset_y_arty', variable_names)


    def test_drag_lock_persists_independently_of_builtin_enable_switch(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        module.SETTINGS = module.sanitize_settings({'enabled': False, 'offset_x_arcade': 0.125})
        self.assertFalse(module.build_settings_template()['enabled'])
        self.assertFalse(module.SETTINGS['disable_dragging'])
        module.on_settings_changed(module.MOD_ID, {'enabled': True, 'disable_dragging': 1})
        module.load_config()
        self.assertTrue(module.build_settings_template()['enabled'])
        self.assertIs(module.SETTINGS['disable_dragging'], True)
        self.assertEqual(module.SETTINGS['offset_x_arcade'], 0.125)
        module.on_settings_changed(module.MOD_ID, {'enabled': False})
        self.assertFalse(module.build_settings_template()['enabled'])
        self.assertTrue(module.SETTINGS['disable_dragging'])


class LocalizationTests(unittest.TestCase):
    def setUp(self):
        previous = sys.modules.get('helpers')
        if previous is None:
            self.addCleanup(sys.modules.pop, 'helpers')
        else:
            self.addCleanup(sys.modules.__setitem__, 'helpers', previous)
        sys.modules['helpers'] = SimpleNamespace(getLanguageCode=lambda: self.language)

    def load_for_language(self, language):
        self.language = language
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        module.templates = SimpleNamespace(
            createCheckbox=module.make_mods_checkbox_dict,
            createDropdown=lambda title, key, *args, **kwargs: {'text': title, 'varName': key},
        )
        return module

    def test_client_language_selects_settings_with_english_fallback(self):
        for language, lock_title in (
                ('ru_RU', 'Отключить перетаскивание мышью'), ('uk', 'Вимкнути перетягування мишею'),
                ('cs', 'Zakázat tažení myší'), ('fr', 'Désactiver le déplacement à la souris'),
                ('pl', 'Wyłącz przeciąganie myszą'), ('de', 'Verschieben mit der Maus deaktivieren'),
                ('es-MX', 'Desactivar arrastre del ratón'), ('unknown', 'Disable mouse dragging')):
            with self.subTest(language=language):
                module = self.load_for_language(language)
                template = module.build_settings_template()
                controls = {c['varName']: c for c in template['column1'] + template['column2']}
                self.assertEqual(controls['disable_dragging']['text'], lock_title)
                self.assertIn('0', controls['text_alpha']['tooltip'])
                self.assertTrue(controls['display_update_interval']['text'])

    def test_chinese_script_and_region_select_settings_and_hud_units(self):
        for locales, title, shadow, name in (
                (('zh', 'zh_CN', 'zh-SG', 'zh-Hans-HK'), '锁定文字位置', '隐藏阴影', '实时散布与剩余缩圈时间'),
                (('zh_TW', 'zh-HK', 'zh_MO', 'zh-Hant-CN'), '鎖定文字位置', '隱藏陰影', '即時擴散與剩餘瞄準時間')):
            for locale in locales:
                with self.subTest(locale=locale):
                    module = self.load_for_language(locale)
                    template = module.build_settings_template()
                    self.assertEqual(template['modDisplayName'], name)
                    controls = {c['varName']: c for c in template['column1'] + template['column2']}
                    self.assertEqual(controls['disable_dragging']['text'], title)
                    self.assertIn(shadow, controls['text_shadow_alpha']['tooltip'])
                    module.GUI = SimpleNamespace(Text=lambda _: SimpleNamespace(), addRoot=lambda label: None)
                    module.RENDERER.update(0.1, 1.25)
                    self.assertEqual(module.RENDERER._aim_time_label.text, '1.25s')

    def test_locked_hud_uses_localized_seconds_in_plain_text_and_flash(self):
        module = self.load_for_language('ru')
        module.SETTINGS.update(disable_dragging=True, show_dispersion=False)
        module.GUI = SimpleNamespace(Text=lambda _: SimpleNamespace(), addRoot=lambda label: None)
        module.RENDERER.update(0.1, 1.25)
        self.assertEqual(module.RENDERER._aim_time_label.text, '1.25 сек')

        labels = {}
        module.COMPONENT_TYPE = SimpleNamespace(LABEL='label')
        module.g_guiFlash = SimpleNamespace(createComponent=lambda alias, kind, props: labels.update({alias: props}))
        module.RENDERER.update(0.1, 1.25)
        self.assertIn('1.25 сек</font>', labels['caphhhAimTimeLabel']['text'])

    def test_manual_language_overrides_client_language_and_sanitizes_invalid(self):
        module = self.load_for_language('zh_CN')
        self.assertEqual(module.SETTINGS['language'], 'auto')
        self.assertEqual(module._TEXT['disable_dragging'], '锁定文字位置')

        module.on_settings_changed(module.MOD_ID, {'language': 'en'})
        self.assertEqual(module.SETTINGS['language'], 'en')
        self.assertEqual(module._TEXT['disable_dragging'], 'Disable mouse dragging')

        module.on_settings_changed(module.MOD_ID, {'language': 'ru'})
        self.assertEqual(module._TEXT['sec_suffix'], ' сек')

        self.assertEqual(module.sanitize_settings({'language': 'zh-TW'})['language'], 'zh_tw')
        self.assertEqual(module.sanitize_settings({'language': 'invalid'})['language'], 'auto')
        self.assertEqual(module.sanitize_settings({'language': 999})['language'], 'auto')

        module.on_settings_changed(module.MOD_ID, {'language': 'auto'})
        self.assertEqual(module._TEXT['disable_dragging'], '锁定文字位置')


class GamefaceTests(unittest.TestCase):
    def setUp(self):
        mod, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        self.mod = mod
        self.hud = mod.RENDERER
        self.now = 0
        self.labels = []
        self.windows = []
        self.frames = []
        mod.GUI = SimpleNamespace(Text=lambda _: SimpleNamespace(), addRoot=self.labels.append,
                                  delRoot=self.labels.remove)
        self.handler = SimpleNamespace(ctrlModeName='arcade')
        mod.BigWorld = SimpleNamespace(screenWidth=lambda: 1920, screenHeight=lambda: 1080,
                                       time=lambda: self.now, player=lambda: SimpleNamespace(inputHandler=self.handler))
        test = self

        class Native(mod._GamefaceHud):
            def __init__(self, owner):
                self.owner = owner
                self.last_layout = self.last_sample = self.bounds = None
                self.deadline = test.now + 5
                self.scale = SimpleNamespace(get=lambda: 1.5)
                self.model = SimpleNamespace(publish=lambda layout, sample: test.frames.append((layout, sample)))
                self.window = SimpleNamespace(load=lambda: test.windows.append(self))

            def close(self):
                self.owner = None
                test.windows.remove(self)

        mod._GamefaceHud = Native
        self.bounds = dict(left=900, right=1020, top=525, bottom=580)

    def test_native_first_frame_replaces_legacy_and_drives_hit_testing(self):
        self.mod.SETTINGS.update(offset_x_sniper=0.25, offset_y_sniper=-0.1)
        self.hud.update(0.127, 1.25)
        self.assertEqual(self.labels[1].text, '1.25s')
        self.windows[0]._frame(self.bounds)
        self.assertFalse(self.labels)
        self.assertTrue(self.hud.is_point_over_hud(950, 540))
        self.assertFalse(self.hud.is_point_over_hud(1100, 540))
        self.hud.update(0.1271, 1.251)
        self.assertEqual(len(self.frames), 1)
        self.handler.ctrlModeName = 'sniper'
        self.hud.update(0.127, 1.25)
        layout, values = self.frames[-1]
        self.assertEqual((layout['x'], layout['y'], layout['scale']), (0.25, -0.1, 1.5))
        self.assertEqual(values, ('0.127', '1.25s'))
        self.assertFalse(self.labels)

    def test_spg_cameras_share_a_position_but_not_the_sniper_appearance(self):
        m = self.mod
        m.SETTINGS.update(offset_x_arcade=0.2, offset_y_arcade=0.1, offset_x_sniper=-0.2, offset_y_sniper=0.3,
                          offset_x_arty=0.05, offset_y_arty=-0.25)
        m.SETTINGS['sniper_profile'] = dict(m._appearance(m.SETTINGS), hud_style='Bracket')
        self.hud.update(0.3, 1.0)
        self.windows[0]._frame(self.bounds)
        for mode, x, y, style in (('strategic', 0.05, -0.25, 'Minimal'), ('arcade', 0.2, 0.1, 'Minimal'),
                                  ('arty', 0.05, -0.25, 'Minimal'), ('sniper', -0.2, 0.3, 'Bracket')):
            self.handler.ctrlModeName = mode
            self.hud.update(0.3, 1.0)
            layout = self.frames[-1][0]
            self.assertEqual((layout['x'], layout['y'], layout['style']), (x, y, style))

    def test_dual_and_twin_gun_drags_persist_as_sniper_across_vehicles(self):
        m = self.mod
        m.SETTINGS.update(offset_x_arcade=0.15, offset_y_arcade=-0.05)
        m.SETTINGS['sniper_profile'] = dict(m._appearance(m.SETTINGS), hud_style='Bracket')
        cursor = SimpleNamespace(inWindow=True, position=(960, 540))
        m.GUI.mcursor = lambda: cursor
        m.Keys = SimpleNamespace(KEY_LEFTMOUSE=1)
        m.BigWorld.isKeyDown = lambda key: key == m.Keys.KEY_LEFTMOUSE
        event = SimpleNamespace(key=1, isMouseButton=lambda: True, isCtrlDown=lambda: True)

        for mode in ('dualgun', 'twinGun'):
            with self.subTest(mode=mode):
                self.handler.ctrlModeName = mode
                self.hud.update(0.3, 1.0)
                self.windows[0]._frame(self.bounds)
                m._HUD_DRAG._on_key_down(event)
                cursor.position = (1152, 648)
                m._HUD_DRAG.on_mouse_delta(192, 108)
                m._HUD_DRAG._on_key_up(event)
                m.load_config()
                for view in (mode, 'arcade', 'sniper'):
                    self.handler.ctrlModeName = view
                    self.hud.update(0.3, 1.0)
                    layout = self.frames[-1][0]
                    expected = (0.15, -0.05, 'Minimal') if view == 'arcade' else (0.1, 0.1, 'Bracket')
                    self.assertEqual((layout['x'], layout['y'], layout['style']), expected)
                m.SETTINGS.update(offset_x_sniper=0.0, offset_y_sniper=0.0)
                cursor.position = (960, 540)

    def test_sniper_snapshot_has_independent_units_layout_and_time_style(self):
        m = self.mod
        profile = m._appearance(m.SETTINGS)
        profile.update(hud_style='Bracket', hud_layout='Horizontal', reverse_order=True,
                       show_meters=True, show_seconds=False, decimal_aim_time=0, split_time=True,
                       label_size=18, time_size=35, time_color='EFAC10', time_weight=700, time_alpha=0.35)
        m.SETTINGS['sniper_profile'] = profile
        self.hud.update(0.327, 1.24)
        self.windows[0]._frame(self.bounds)
        self.handler.ctrlModeName = 'sniper'
        self.hud.update(0.327, 1.24)
        layout, sample = self.frames[-1]
        self.assertEqual(sample, ('0.327 m', '1'))
        self.assertEqual((layout['style'], layout['layout'], layout['reverse']), ('Bracket', 'Horizontal', True))
        self.assertEqual(layout['labelSize'], 18)
        self.assertEqual((layout['timeSize'], layout['timeWeight'], layout['timeAlpha'], layout['timeColor']),
                         (35, 700, 0.35, '#EFAC10'))
        self.handler.ctrlModeName = 'arcade'
        self.hud.update(0.327, 1.24)
        self.assertEqual(self.frames[-1][1], ('0.327', '1.24s'))
        self.assertEqual(self.frames[-1][0]['style'], 'Minimal')
        self.assertEqual(self.frames[-1][0]['labelSize'], 14)

    def test_older_config_preserves_precision_and_rejects_malformed_appearance(self):
        m = self.mod
        s = m.sanitize_settings(dict(font_size=27, decimal_dispersion=6, offset_x_sniper=0.31,
                                     outline_width=100, time_alpha=-1, font_weight=999,
                                     time_color='bad', preview_scene='Snow', sniper_profile={'offset_x_arcade': 0.2}))
        self.assertNotIn('preview_scene', s)
        self.assertEqual((s['font_size'], s['label_size'], s['decimal_dispersion'], s['offset_x_sniper']), (27, 14, 6, 0.31))
        self.assertEqual(m.sanitize_settings(dict(label_size=99))['label_size'], 36)
        self.assertEqual(m.sanitize_settings(dict(label_size=2))['label_size'], 8)
        self.assertEqual((s['outline_width'], s['time_alpha'], s['font_weight']), (8, 0, 600))
        self.assertEqual(s['time_color'], 'EBF8FF')
        self.assertIsNone(s['sniper_profile'])

    def test_timeout_keeps_current_values_until_next_vehicle(self):
        self.hud.update(0.4, 1.0)
        late = self.windows[0]
        self.now = 6
        self.hud.update(0.3, 0.6)
        late._frame(self.bounds)
        self.hud.update(0.2, 0.1)
        self.assertFalse(self.windows)
        self.assertEqual(self.labels[1].text, '0.10s')
        self.hud.destroy()
        self.hud.update(0.35, 0.5)
        self.assertEqual(self.frames[-1][1], ('0.350', '0.50s'))

    def test_hidden_interface_and_death_reject_late_frames(self):
        self.hud.update(0.3, 1.0)
        old = self.windows[0]
        old._frame(self.bounds)
        self.hud.on_visibility(SimpleNamespace(ctx={'visible': False}))
        self.hud.update(0.4, 2.0)
        self.assertIsNone(self.frames[-1][1])
        self.assertFalse(self.labels)
        self.assertFalse(self.hud.is_point_over_hud(960, 540))
        self.hud.on_visibility(SimpleNamespace(ctx={'visible': True}))
        self.hud.update(0.4, 2.0)
        self.assertEqual(self.frames[-1][1], ('0.400', '2.00s'))
        self.assertFalse(self.labels)
        new = self.windows[0]
        self.mod._clear_own_vehicle_hud()
        new._frame({'failed': True})
        self.assertFalse(self.labels)
        self.assertFalse(self.windows)

    def test_draw_failure_restores_latest_sample_and_style_survives_reload(self):
        self.mod.on_settings_changed(self.mod.MOD_ID, {'hud_style': 2, 'show_dispersion': False})
        self.mod.load_config()
        self.hud.update(0.1, 0.75)
        self.assertEqual(self.frames[0][0]['style'], 'Arc')
        self.assertEqual(self.frames[0][1], ('', '0.75s'))
        native = self.windows[0]
        native._frame(self.bounds)
        self.hud.update(0.1, 0.31)
        native._frame({'failed': True})
        self.assertFalse(self.windows)
        self.assertEqual(self.labels[1].text, '0.31s')
        self.assertFalse(self.labels[0].visible)
        self.mod.on_settings_changed(self.mod.MOD_ID, {'hud_style': 'invalid', 'show_aim_time': False})
        self.hud.update(0.1, 0.0)
        self.assertEqual(self.mod.SETTINGS['hud_style'], 'Minimal')
        self.assertFalse(self.labels[1].visible)


class HudDragTests(unittest.TestCase):
    def setUp(self):
        self.module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        self.drag = self.module._HUD_DRAG
        self.cursor = SimpleNamespace(inWindow=True, position=(1750, 950))
        self.module.GUI = SimpleNamespace(mcursor=lambda: self.cursor)
        self.module.Keys = SimpleNamespace(KEY_LEFTMOUSE=1, KEY_LCONTROL=2)
        self.pressed = {1, 2}
        self.event = SimpleNamespace(key=1, isMouseButton=lambda: True, isCtrlDown=lambda: 2 in self.pressed)
        self.module.BigWorld = SimpleNamespace(
            screenWidth=lambda: 1920, screenHeight=lambda: 1080,
            isKeyDown=self.pressed.__contains__, player=lambda: None,
        )
        self.module.RENDERER.update = lambda *args: None
        self.saved = []
        self.module.save_config = lambda: self.saved.append(self.module._get_active_offsets())

    def move(self, x, y):
        old_x, old_y = self.cursor.position
        self.cursor.position = (x, y)
        self.drag.on_mouse_delta(x - old_x, y - old_y)

    def test_drag_in_either_spg_camera_only_moves_artillery(self):
        m = self.module
        handler = SimpleNamespace(ctrlModeName='strategic')
        m.BigWorld.player = lambda: SimpleNamespace(inputHandler=handler)
        m.SETTINGS.update(offset_x_arcade=-0.3, offset_y_sniper=0.25)
        self.cursor.position = (960, 540)
        self.drag._on_key_down(self.event)
        self.move(1152, 648)
        self.drag._on_key_up(self.event)
        handler.ctrlModeName = 'arty'
        self.drag._on_key_down(self.event)
        self.move(1344, 756)
        self.drag._on_key_up(self.event)
        self.assertEqual(self.saved, [(0.1, 0.1), (0.2, 0.2)])
        for mode, expected in (('strategic', (0.2, 0.2)), ('arcade', (-0.3, 0.0)), ('sniper', (0.0, 0.25))):
            handler.ctrlModeName = mode
            self.assertEqual(m._get_active_offsets(), expected)

    def test_drag_lock_blocks_both_keydown_and_delta_only_start(self):
        self.module.SETTINGS['disable_dragging'] = True
        self.cursor.position = (960, 540)
        self.drag._on_key_down(self.event)
        self.move(1152, 648)
        self.drag._on_key_up(self.event)
        self.move(960, 540)
        self.move(1152, 648)
        self.drag._on_key_up(self.event)
        self.assertEqual(self.module._get_active_offsets(), (0.0, 0.0))
        self.assertEqual(self.saved, [])

    def test_lock_during_drag_keeps_current_position_until_a_new_press(self):
        self.cursor.position = (960, 540)
        self.drag._on_key_down(self.event)
        self.move(1152, 648)
        self.module.on_settings_changed(self.module.MOD_ID, {'disable_dragging': True})
        self.move(1344, 756)
        self.assertEqual(self.module._get_active_offsets(), (0.1, 0.1))
        self.module.on_settings_changed(self.module.MOD_ID, {'disable_dragging': False})
        self.move(1152, 648)
        self.move(1344, 756)
        self.assertEqual(self.module._get_active_offsets(), (0.1, 0.1))
        self.drag._on_key_up(self.event)
        self.cursor.position = (1152, 648)
        self.drag._on_key_down(self.event)
        self.move(1344, 756)
        self.drag._on_key_up(self.event)
        self.assertEqual(self.saved[-1], (0.2, 0.2))

    def test_ctrl_minimap_click_with_jitter_does_not_save_or_move_hud(self):
        self.drag._on_key_down(self.event)
        self.move(1751, 949)
        self.move(1752, 948)
        self.drag._on_key_up(self.event)
        self.assertEqual(self.module._get_active_offsets(), (0.0, 0.0))
        self.assertEqual(self.saved, [])

    def test_minimap_press_cannot_pick_up_hud_on_first_move_across_it(self):
        self.drag._on_key_down(self.event)
        self.move(960, 540)
        self.move(1152, 648)
        self.drag._on_key_up(self.event)
        self.assertEqual(self.module._get_active_offsets(), (0.0, 0.0))
        self.assertEqual(self.saved, [])

    def test_missing_key_events_only_allow_first_sample_to_start_drag(self):
        self.move(1751, 950)
        self.move(960, 540)
        self.move(1152, 648)
        self.pressed.remove(1)
        self.move(960, 540)
        self.assertEqual(self.module._get_active_offsets(), (0.0, 0.0))
        self.assertEqual(self.saved, [])

        self.pressed.add(1)
        self.move(961, 540)
        self.move(1153, 648)
        self.pressed.remove(1)
        self.move(1154, 648)
        self.assertEqual(self.saved, [(0.1, 0.1)])

    def test_new_press_on_hud_after_minimap_click_saves_drag_outside_hud(self):
        self.drag._on_key_down(self.event)
        self.drag._on_key_up(self.event)
        self.cursor.position = (0.0, 0.0)  # Clip-space center.
        self.drag._on_key_down(self.event)
        self.move(0.5, -0.5)
        self.drag._on_key_up(self.event)
        self.assertEqual(self.saved, [(0.25, 0.25)])


class DestroyedVehicleHudTests(unittest.TestCase):
    def test_vehicle_death_health_update_clears_hud_before_original(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        avatar = _FakeAvatar(vehicle_id=7, alive=True)
        renderer = _FakeRenderer()
        module.BigWorld = _FakeBigWorld(avatar)
        module.RENDERER = renderer
        module.AIMING_RUNTIME['vehicle_id'] = 7
        module.AIMING_RUNTIME['ideal_dispersion'] = 0.3
        module.AIMING_RUNTIME['aiming_time'] = 2.0
        calls = []

        def original(self, vehicle_id, health, death_reason_id, is_crew_active, is_respawn):
            calls.append((self, vehicle_id, health, death_reason_id, is_crew_active, is_respawn, renderer.destroy_calls))
            return 'original-result'

        result = module.hook_update_vehicle_health(original, avatar, 7, 0, 1, True, False)

        self.assertEqual(result, 'original-result')
        self.assertEqual(renderer.destroy_calls, 1)
        self.assertEqual(calls[0][-1], 1)
        self.assertIsNone(module.AIMING_RUNTIME['vehicle_id'])
        self.assertIsNone(module.AIMING_RUNTIME['ideal_dispersion'])
        self.assertEqual(module.AIMING_RUNTIME['aiming_time'], 0.0)

    def test_update_display_does_not_restore_hud_after_death(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        avatar = _FakeAvatar(vehicle_id=7, alive=False)
        renderer = _FakeRenderer()
        module.BigWorld = _FakeBigWorld(avatar)
        module.RENDERER = renderer

        module.update_display(avatar, 12.5, 0.75)

        self.assertEqual(renderer.update_calls, [])
        self.assertEqual(renderer.destroy_calls, 1)

    def test_dispersion_hook_does_not_restore_hud_after_death(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        avatar = _FakeAvatar(vehicle_id=7, alive=False)
        renderer = _FakeRenderer()
        module.BigWorld = _FakeBigWorld(avatar)
        module.RENDERER = renderer

        result = module.hook_get_own_vehicle_shot_dispersion_angle(
            lambda _self, _turret_rotation_speed, _with_shot=0: (0.12, 0.12),
            avatar,
            0.0,
            0,
        )

        self.assertEqual(result, (0.12, 0.12))
        self.assertEqual(renderer.update_calls, [])
        self.assertEqual(renderer.destroy_calls, 1)


class _FakeMouseEvent(object):
    def __init__(self, dx, dy, dz):
        self.dx = dx
        self.dy = dy
        self.dz = dz


class MouseEventSignatureTests(unittest.TestCase):
    """The client must keep receiving mouse deltas on both the <=2.3 and >=2.4 signatures."""

    def setUp(self):
        self.module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        self.deltas = []
        self.module._HUD_DRAG.on_mouse_delta = lambda dx, dy: self.deltas.append((dx, dy))

    def test_legacy_delta_signature_forwards_to_client(self):
        forwarded = []

        def original(_self, dx, dy, dz):
            forwarded.append((dx, dy, dz))
            return 'handled'

        result = self.module.hook_avatar_handle_mouse_event(original, object(), 3, -4, 0)

        self.assertEqual(result, 'handled')
        self.assertEqual(forwarded, [(3, -4, 0)])
        self.assertEqual(self.deltas, [(3.0, -4.0)])

    def test_event_object_signature_forwards_to_client(self):
        event = _FakeMouseEvent(5, 6, 1)
        forwarded = []

        def original(_self, mouse_event):
            forwarded.append(mouse_event)
            return 'handled'

        result = self.module.hook_avatar_handle_mouse_event(original, object(), event)

        self.assertEqual(result, 'handled')
        self.assertEqual(forwarded, [event])
        self.assertEqual(self.deltas, [(5.0, 6.0)])

    def test_unknown_signature_still_forwards_to_client(self):
        forwarded = []

        def original(_self, *args):
            forwarded.append(args)
            return 'handled'

        result = self.module.hook_avatar_handle_mouse_event(original, object(), object())

        self.assertEqual(result, 'handled')
        self.assertEqual(len(forwarded), 1)
        self.assertEqual(self.deltas, [])


class TargetingInfoSignatureTests(unittest.TestCase):
    def test_targeting_info_forwards_all_arguments(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        avatar = _FakeAvatar(vehicle_id=7)
        avatar.vehicleTypeDescriptor = _FakeVehicleDescriptor(shot_dispersion_angle=0.1)
        module.BigWorld = _FakeBigWorld(avatar)
        forwarded = []

        def original(_self, *args):
            forwarded.append(args)
            return 'handled'

        args = (7, 0.1, 0.2, 0.3, 0.4, 1.5, 0.6, 0.7, 0.8, 0.9, 2.5)
        result = module.hook_update_targeting_info(original, avatar, *args)

        self.assertEqual(result, 'handled')
        self.assertEqual(forwarded, [args])
        self.assertEqual(module.AIMING_RUNTIME['aiming_time'], 2.5)


if __name__ == '__main__':
    unittest.main()

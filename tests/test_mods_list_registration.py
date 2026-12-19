import importlib.util
import json
import os
import sys
import tempfile
import types
import unittest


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


class _FakeModsListApi(object):
    """Mirrors the parameter validation of poliroid ModsListApi 1.7.x."""

    MANDATORY = ('name', 'description', 'enabled', 'login', 'lobby', 'callback')

    def __init__(self):
        self.modifications = {}
        self.errors = []

    def addModification(self, id=None, name=None, description=None, icon=None,
                        enabled=None, login=None, lobby=None, callback=None):
        arguments = {
            'id': id, 'name': name, 'description': description, 'icon': icon,
            'enabled': enabled, 'login': login, 'lobby': lobby, 'callback': callback,
        }
        if any(arguments[key] is None for key in self.MANDATORY):
            self.errors.append(
                'Method @addModification requires mandatory parameters [%s]' % ', '.join(self.MANDATORY)
            )
            return
        self.modifications[id] = arguments


def install_fake_mods_list_api(test_case):
    api = _FakeModsListApi()
    package = types.ModuleType('gui')
    package.__path__ = []
    submodule = types.ModuleType('gui.modsListApi')
    submodule.g_modsListApi = api
    package.modsListApi = submodule

    saved = {name: sys.modules.get(name) for name in ('gui', 'gui.modsListApi')}

    def restore():
        for name, value in saved.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value

    test_case.addCleanup(restore)
    sys.modules['gui'] = package
    sys.modules['gui.modsListApi'] = submodule
    return api


class _SettingsMenu(object):
    def __init__(self, saved=None):
        self.saved = saved
        self.panels = {}
        self.callbacks = {}

    def setModTemplate(self, linkage, template, callback):
        self.panels[linkage] = template
        self.callbacks[linkage] = callback
        return self.saved

    def getModSettings(self, linkage, template):
        return self.saved

    def registerCallback(self, linkage, callback):
        self.callbacks[linkage] = callback


def install_settings_menu(test_case, name, menu):
    previous = sys.modules.get(name)
    if previous is None:
        test_case.addCleanup(sys.modules.pop, name, None)
    else:
        test_case.addCleanup(sys.modules.__setitem__, name, previous)
    provider = types.ModuleType(name)
    provider.g_modsSettingsApi = menu
    provider.templates = types.SimpleNamespace(
        createCheckbox=lambda title, key, value, **kw: {'varName': key, 'value': value},
        createDropdown=lambda title, key, options, value, **kw: {'varName': key, 'value': value},
    )
    sys.modules[name] = provider


class SettingsProviderTests(unittest.TestCase):
    def setUp(self):
        self.mods_list = install_fake_mods_list_api(self)

    def load(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        return module

    def test_menu_preview_tracks_drafts_presets_and_cancel_without_writing(self):
        class OpenEvent(list):
            def __iadd__(self, callback):
                self.append(callback)
                return self

            def __isub__(self, callback):
                self.remove(callback)
                return self

        class Menu(_SettingsMenu):
            def setModTemplate(self, linkage, template, callback, buttonHandler):
                self.button = buttonHandler
                return super().setModTemplate(linkage, template, callback)

            def registerLiveSettingsChange(self, linkage, callback, fullsettings):
                self.live = callback

            def unregisterLiveSettingsChange(self, linkage, callback):
                if callback == self.live:
                    self.live = None

            def setControlValue(self, linkage, key, value):
                self.draft[key] = value
                self.live(linkage, self.draft)

        native = Menu()
        native.onWindowOpened = OpenEvent()
        native.onWindowClosed = OpenEvent()
        native.draft = {}
        install_settings_menu(self, 'gui.aslainMenu', native)
        module = self.load()
        self.assertEqual(len(native.onWindowOpened), 1)
        pending = []
        module.BigWorld = types.SimpleNamespace(callback=lambda delay, fn: pending.append(fn), screenHeight=lambda: 1080)
        frames = []
        module._preview_model = lambda: types.SimpleNamespace(show=frames.append)
        module.SETTINGS.update(offset_x_arcade=0.15, decimal_dispersion=5)
        module.save_config()
        with open(module.CONFIG_RELATIVE_PATH, 'rb') as config:
            before = config.read()
        native.onWindowOpened[0]()
        pending.pop()()
        initial = frames[-1]
        self.assertTrue(initial['minimalLabels'])
        self.assertEqual(initial['labelSize'], 14)
        native.setControlValue(module.MOD_ID, 'minimal_labels', False)
        self.assertFalse(frames[-1]['minimalLabels'])
        self.assertTrue(frames[-1]['showDispersion'] and frames[-1]['showTime'])
        panel = native.panels[module.MOD_ID]
        type_controls = [c['varName'] for c in panel['column3'] + panel['column4']
                         if c.get('tab') == module._TEXT['type_tab']]
        self.assertIn('label_size', type_controls)
        presets = {button['name']: row['varName'] for row in panel['column2']
                   for button in row.get('buttons', [])}
        self.assertEqual(set(presets), set(module.SETTING_OPTIONS['hud_style']))
        for style, size, color in module._HUD_PRESETS:
            native.button(module.MOD_ID, presets[style], None, style)
            self.assertEqual((frames[-1]['style'], frames[-1]['size'], frames[-1]['color']), (style, size, '#' + color))
            self.assertFalse(frames[-1]['minimalLabels'])
        native.button(module.MOD_ID, presets['Ribbon'], None, 'Ribbon')
        native.setControlValue(module.MOD_ID, 'text_color_hex', '#2143af')
        native.setControlValue(module.MOD_ID, 'font_size', 40)
        native.setControlValue(module.MOD_ID, 'label_size', 10)
        self.assertEqual(frames[-1]['size'], 48)
        self.assertEqual(frames[-1]['labelSize'], 18)
        self.assertEqual(frames[-1]['color'], '#2143AF')
        with open(module.CONFIG_RELATIVE_PATH, 'rb') as config:
            self.assertEqual(config.read(), before)
        native.onWindowClosed[0]()
        native.onWindowOpened[0]()
        pending.pop()()
        self.assertEqual(frames[-1], initial)
        native.callbacks[module.MOD_ID](module.MOD_ID, native.draft)
        module.load_config()
        self.assertEqual(module.SETTINGS['hud_style'], 'Ribbon')
        self.assertFalse(module.SETTINGS['minimal_labels'])
        self.assertEqual(module.SETTINGS['text_color_hex'], '2143AF')
        self.assertEqual(module.SETTINGS['font_size'], 48)
        self.assertEqual(module.SETTINGS['label_size'], 18)
        self.assertEqual(module.SETTINGS['offset_x_arcade'], 0.15)
        self.assertEqual(module.SETTINGS['decimal_dispersion'], 5)
        module.fini()
        self.assertIsNone(native.live)
        self.assertFalse(native.onWindowOpened)

    def test_profile_actions_roundtrip_only_appearance_and_reject_bad_imports(self):
        m = self.load()
        m.SETTINGS.update(offset_y_arcade=0.3, offset_x_sniper=-0.15, offset_x_arty=0.2, offset_y_arty=-0.2,
                          disable_dragging=True)
        changes = {}
        api = types.SimpleNamespace(setControlValue=lambda linkage, key, val: changes.update({key: val}))
        preview = m._MenuPreview(api)
        preview.draft = m.SETTINGS.copy()
        preview.changed(m.MOD_ID, {'hud_style': 4, 'time_alpha': 0.53, 'time_size': 15, 'slot': 1,
                                    'show_seconds': False, 'animations': False, 'time_color': 'C9DAED'})
        def action(row, name):
            preview.preset(m.MOD_ID, row, None, name)
        action('slot_actions', 'save')
        action('io', 'export')
        action('sniper', 'capture')
        self.assertEqual(m.SETTINGS['sniper_profile']['hud_style'], 'Ribbon')
        self.assertEqual(m.SETTINGS['sniper_profile']['time_size'], 23)
        self.assertNotIn('offset_x_sniper', m._read_profile(2))
        self.assertNotIn('offset_x_arty', m._read_profile(2))
        self.assertEqual(m._read_profile(), m._read_profile(2))
        preview.changed(m.MOD_ID, {'hud_style': 1, 'time_size': 0, 'animations': True})
        for row, name in [('slot_actions', 'load'), ('io', 'import'), ('sniper', 'load')]:
            changes.clear()
            action(row, name)
            self.assertEqual(changes, {'hud_style': 4, 'time_size': 15, 'animations': False})
        self.assertEqual(m.SETTINGS['offset_x_sniper'], -0.15)
        self.assertEqual(m.SETTINGS['offset_y_arcade'], 0.3)
        self.assertTrue(m.SETTINGS['disable_dragging'])
        changes.clear()
        for content in ('{', '[]', '{"version":1,"appearance":{"font_size":999}}', '{"version":2}'):
            with open(m._profile_path(), 'w') as stream:
                stream.write(content)
            action('io', 'import')
            self.assertEqual(preview.message, m._TEXT['empty'])
            self.assertFalse(changes)
        action('sniper', 'link')
        action('reset_position', 'reset_position')
        m.load_config()
        self.assertIsNone(m.SETTINGS['sniper_profile'])
        self.assertTrue(all(m.SETTINGS[k] == 0 for k in m.POSITION_SETTING_KEYS))
        self.assertEqual((m.SETTINGS['offset_x_arty'], m.SETTINGS['offset_y_arty']), (0.0, 0.0))

    def test_native_panel_owns_settings_when_both_menus_are_installed(self):
        native = _SettingsMenu({'disable_dragging': True, 'show_aim_time': False})
        legacy = _SettingsMenu({'show_aim_time': True})
        install_settings_menu(self, 'gui.aslainMenu', native)
        install_settings_menu(self, 'gui.modsSettingsApi', legacy)
        module = self.load()
        panel = native.panels[module.MOD_ID]
        self.assertEqual(panel['modVersion'], module.MOD_VERSION)
        self.assertEqual(panel['modAuthor'], 'Caph-dev')
        self.assertIn('disable_dragging', [c['varName'] for c in panel['column1'] + panel['column2']])
        self.assertTrue(module.SETTINGS['disable_dragging'])
        self.assertFalse(module.SETTINGS['show_aim_time'])
        self.assertFalse(legacy.callbacks)
        self.assertNotIn(module.MOD_ID, self.mods_list.modifications)

    def test_aslain_only_applies_changes_and_keeps_dragged_positions(self):
        native = _SettingsMenu()
        install_settings_menu(self, 'gui.aslainMenu', native)
        module = self.load()
        module.SETTINGS.update(offset_x_arcade=0.15, offset_y_sniper=-0.1, offset_x_arty=0.12, offset_y_arty=-0.2)
        native.callbacks[module.MOD_ID](module.MOD_ID, {
            'enabled': False, 'disable_dragging': True, 'offset_x_arcade': 0, 'offset_y_sniper': 0,
            'offset_x_arty': 0, 'offset_y_arty': 0,
        })
        with open(module.CONFIG_RELATIVE_PATH) as config:
            saved = json.load(config)
        self.assertFalse(saved['enabled'])
        self.assertTrue(saved['disable_dragging'])
        self.assertEqual(saved['offset_x_arcade'], 0.15)
        self.assertEqual(saved['offset_y_sniper'], -0.1)
        self.assertEqual((saved['offset_x_arty'], saved['offset_y_arty']), (0.12, -0.2))

    def test_unavailable_gameface_uses_original_menu_and_mods_list(self):
        native, legacy = _SettingsMenu(), _SettingsMenu()
        native.canOpenWindow = lambda: False
        install_settings_menu(self, 'gui.aslainMenu', native)
        install_settings_menu(self, 'gui.modsSettingsApi', legacy)
        module = self.load()
        self.assertFalse(native.panels)
        self.assertIn(module.MOD_ID, self.mods_list.modifications)
        self.assertNotIn('modAuthor', legacy.panels[module.MOD_ID])
        legacy.callbacks[module.MOD_ID](module.MOD_ID, {'show_dispersion': False})
        self.assertFalse(module.SETTINGS['show_dispersion'])

    def test_legacy_alias_cannot_register_unavailable_aslain_twice(self):
        menu = _SettingsMenu()
        menu.canOpenWindow = lambda: False
        install_settings_menu(self, 'gui.aslainMenu', menu)
        install_settings_menu(self, 'gui.modsSettingsApi', menu)
        module = self.load()
        self.assertNotIn(module.MOD_ID, self.mods_list.modifications)
        self.assertFalse(menu.panels)

    def test_json_without_either_menu_survives_reload(self):
        module = self.load()
        with open(module.CONFIG_RELATIVE_PATH, 'w') as config:
            json.dump({'disable_dragging': True, 'offset_x_sniper': 0.25}, config)
        module.fini()
        module.init()
        self.assertTrue(module.SETTINGS['disable_dragging'])
        self.assertEqual(module.SETTINGS['offset_x_sniper'], 0.25)
        self.assertNotIn(module.MOD_ID, self.mods_list.modifications)

    def test_manual_language_switch_in_aslain_rebuilds_template_and_preserves_button_handler(self):
        class OpenEvent(list):
            def __iadd__(self, callback):
                self.append(callback)
                return self

            def __isub__(self, callback):
                self.remove(callback)
                return self

        class Menu(_SettingsMenu):
            def __init__(self):
                super().__init__()
                self.registrations = []

            def setModTemplate(self, linkage, template, callback, buttonHandler=None):
                self.registrations.append((linkage, template, callback, buttonHandler))
                self.button = buttonHandler
                return super().setModTemplate(linkage, template, callback)

            def registerLiveSettingsChange(self, linkage, callback, fullsettings):
                self.live = callback

            def unregisterLiveSettingsChange(self, linkage, callback):
                if callback == self.live:
                    self.live = None

            def setControlValue(self, linkage, key, value):
                self.draft[key] = value
                self.live(linkage, self.draft)

        previous_helpers = sys.modules.get('helpers')
        if previous_helpers is None:
            self.addCleanup(sys.modules.pop, 'helpers', None)
        else:
            self.addCleanup(sys.modules.__setitem__, 'helpers', previous_helpers)
        sys.modules['helpers'] = types.SimpleNamespace(getLanguageCode=lambda: 'en')

        native = Menu()
        native.onWindowOpened = OpenEvent()
        native.onWindowClosed = OpenEvent()
        native.draft = {}
        install_settings_menu(self, 'gui.aslainMenu', native)
        module = self.load()

        panel = native.panels[module.MOD_ID]
        general_controls = {c['varName']: c for c in panel['column3'] + panel['column4']
                            if c.get('tab') == module._TEXT['general_tab']}
        self.assertIn('language', general_controls)
        self.assertEqual(general_controls['language']['options'][0]['label'], 'Auto (Game Client)')
        self.assertIn('简体中文 (zh_cn)', [o['label'] for o in general_controls['language']['options']])

        pending = []
        module.BigWorld = types.SimpleNamespace(callback=lambda delay, fn: pending.append(fn), screenHeight=lambda: 1080)
        frames = []
        module._preview_model = lambda: types.SimpleNamespace(show=frames.append)
        native.onWindowOpened[0]()
        pending.pop()()
        ru_idx = module._LANGUAGE_CODES.index('ru')
        native.setControlValue(module.MOD_ID, 'language', ru_idx)
        self.assertEqual(frames[-1]['secondsUnit'], ' сек')

        zh_idx = module._LANGUAGE_CODES.index('zh_cn')
        native.callbacks[module.MOD_ID](module.MOD_ID, {'language': zh_idx})
        self.assertEqual(module.SETTINGS['language'], 'zh_cn')
        self.assertEqual(module._TEXT['mod_name'], '实时散布与剩余缩圈时间')
        self.assertEqual(len(native.registrations), 2)
        _linkage, updated_panel, _cb, button_handler = native.registrations[-1]
        self.assertEqual(updated_panel['modDisplayName'], '实时散布与剩余缩圈时间')
        self.assertIsNotNone(button_handler)

        with open(module.CONFIG_RELATIVE_PATH) as config:
            saved = json.load(config)
        self.assertEqual(saved['language'], 'zh_cn')

        module.fini()
        module.init()
        self.assertEqual(module.SETTINGS['language'], 'zh_cn')
        self.assertEqual(module._TEXT['disable_dragging'], '锁定文字位置')


class ModsListRegistrationTests(unittest.TestCase):
    def test_registration_passes_all_mandatory_parameters(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        api = install_fake_mods_list_api(self)

        module.register_mods_list()

        self.assertEqual(api.errors, [])
        self.assertIn(module.MOD_ID, api.modifications)
        registered = api.modifications[module.MOD_ID]
        self.assertEqual(registered['name'], module.MOD_NAME)
        self.assertTrue(registered['lobby'])
        self.assertTrue(callable(registered['callback']))

    def test_mod_list_description_uses_client_language_on_startup(self):
        api = install_fake_mods_list_api(self)
        install_settings_menu(self, 'gui.modsSettingsApi', _SettingsMenu())
        previous = sys.modules.get('helpers')
        if previous is None:
            self.addCleanup(sys.modules.pop, 'helpers')
        else:
            self.addCleanup(sys.modules.__setitem__, 'helpers', previous)
        sys.modules['helpers'] = types.SimpleNamespace(getLanguageCode=lambda: 'fr')
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        self.assertIn('temps de visée restant', api.modifications[module.MOD_ID]['description'])
        self.assertEqual(api.modifications[module.MOD_ID]['name'], 'Dispersion actuelle et temps de visée restant')

    def test_missing_mods_list_api_is_ignored(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        module.register_mods_list()

    def test_init_only_runs_once(self):
        install_fake_mods_list_api(self)
        install_settings_menu(self, 'gui.modsSettingsApi', _SettingsMenu())
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        calls = []
        module.register_mods_list = lambda: calls.append('registered')
        module.MOD_INITIALIZED = False

        module.init()
        module.init()

        self.assertEqual(calls, ['registered'])

    def test_fini_only_runs_once(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        calls = []
        module.RENDERER.destroy = lambda: calls.append('destroyed')
        module.MOD_INITIALIZED = True

        module.fini()
        module.fini()

        self.assertEqual(calls, ['destroyed'])


if __name__ == '__main__':
    unittest.main()

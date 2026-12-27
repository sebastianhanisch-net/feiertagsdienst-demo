"""Presets: vollständig, Werte auf den Reglern, Standard-Preset = Standardeinstellungen, Permalink."""

import ftd_constants as C
import ftd_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name


def test_preset_values_are_on_the_sliders():
    for preset in C.PRESETS.values():
        for key, state_key in P.PRESET_KEYS.items():
            assert P.clean_value(P.SETTING_SPECS[state_key], str(preset[key])) == preset[key], (key, preset[key])


def test_default_preset_equals_the_default_settings():
    preset = C.PRESETS["Praxisgemeinschaft (Voreinstellung)"]
    assert all(preset[key] == P.SETTING_SPECS[state_key].default for key, state_key in P.PRESET_KEYS.items())


def test_permalink_values_are_clipped_and_snapped():
    spec = P.SETTING_SPECS
    assert P.clean_value(spec["personen_slider"], "999") == C.N_MAX
    assert P.clean_value(spec["ausfall_slider"], "13") == 15
    assert P.clean_value(spec["kappa_slider"], "3") == 2.0 and P.clean_value(spec["kappa_slider"], "nan") is None
    assert P.clean_value(spec["jahre_slider"], "x") is None

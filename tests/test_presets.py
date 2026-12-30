"""Presets: vollständig, gültige Werte, das erste gleich den Standardeinstellungen."""

import mwa_constants as C
import mwa_evaluation as E
import mwa_presets as P


def test_jedes_preset_hat_hilfetext_und_alle_regler():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        for key, value in preset.items():
            assert value in P.SETTING_SPECS[P.PRESET_KEYS[key]].options, (name, key)


def test_das_erste_preset_ist_die_standardeinstellung():
    assert E.Settings(**next(iter(C.PRESETS.values()))) == E.Settings()

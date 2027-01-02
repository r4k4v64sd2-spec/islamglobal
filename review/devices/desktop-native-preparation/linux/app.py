#!/usr/bin/python3
"""Native Linux preparation screen. No networking, accounts or lesson content."""
import argparse
import json
import os
from pathlib import Path

KEYS = ('heading', 'lead', 'preparation', 'principles')
LOCALES = ('en', 'tr', 'ar')


def load_messages():
    adjacent = Path(__file__).resolve().with_name('Holding.json')
    return json.loads(adjacent.read_text(encoding='utf-8'))


def select_locale(raw):
    normalized = raw.split('.')[0].split('@')[0].replace('_', '-').lower()
    base = normalized.split('-')[0]
    return base if base in LOCALES else 'en'


def self_test(messages):
    assert set(messages) == set(LOCALES)
    for lang in LOCALES:
        assert set(messages[lang]) == set(KEYS)
        assert all(isinstance(messages[lang][key], str) and messages[lang][key].strip()
                   for key in KEYS)
    cases = {'tr_TR.UTF-8': 'tr', 'ar_SA': 'ar', 'en-US': 'en', 'de_DE.UTF-8': 'en',
             'C': 'en', '': 'en', 'AR-eg': 'ar', 'tr@custom': 'tr'}
    for value, expected in cases.items():
        assert select_locale(value) == expected
    print('PASS Linux packaged locale self-test: 3 shared locales, 8 selection cases')


def create_window(lang, message):
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Atk', '1.0')
    from gi.repository import Gtk, Atk, Gdk
    window = Gtk.Window(title='ISLAMGLOBAL')
    window.set_default_size(640, 440)
    window.set_size_request(320, 250)
    direction = Gtk.TextDirection.RTL if lang == 'ar' else Gtk.TextDirection.LTR
    window.set_direction(direction)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    scroll.set_direction(direction)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
    box.set_direction(direction)
    box.set_margin_start(20)
    box.set_margin_end(20)
    box.set_margin_top(22)
    box.set_margin_bottom(22)
    scroll.add(box)
    window.add(scroll)
    labels = {}
    for key, value in [('brand', 'ISLAMGLOBAL')] + [(k, message[k]) for k in KEYS]:
        label = Gtk.Label(label=value)
        label.set_line_wrap(True)
        label.set_max_width_chars(70)
        label.set_xalign(1.0 if lang == 'ar' and key != 'brand' else 0.0)
        label.set_direction(Gtk.TextDirection.LTR if key == 'brand' else direction)
        label.set_selectable(True)
        label.set_can_focus(True)
        label.get_style_context().add_class('ig-' + key)
        if key in ('brand', 'heading'):
            label.get_accessible().set_role(Atk.Role.HEADING)
        box.pack_start(label, False, False, 0)
        labels[key] = label
    css = Gtk.CssProvider()
    css.load_from_data(b'''
        window, viewport {background-color: #fbfaf5; color: #20281f;}
        label {color: #20281f; font-size: 13pt;}
        .ig-brand {color: #175c43; font-weight: 700; font-size: 12pt;}
        .ig-heading {color: #0e3b2c; font-weight: 700; font-size: 23pt;}
        .ig-preparation {color: #203b2f; background: #fcebef; padding: 12px;}
        .ig-principles {color: #57604f; font-size: 11pt;}
        label:focus {outline: 2px solid #175c43; outline-offset: 3px;}
    ''')
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css,
                                              Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    window.connect('destroy', lambda *_: Gtk.main_quit())
    return window, scroll, labels, Gtk


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--language', default=os.environ.get('LC_ALL') or
                        os.environ.get('LC_MESSAGES') or os.environ.get('LANG', 'en'))
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--smoke-test', action='store_true')
    args = parser.parse_args()
    messages = load_messages()
    if args.self_test:
        self_test(messages)
        return
    lang = select_locale(args.language)
    window, scroll, labels, Gtk = create_window(lang, messages[lang])
    window.show_all()
    if args.smoke_test:
        from gi.repository import GLib
        result = []
        def test():
            try:
                assert window.get_visible() and scroll.get_visible()
                assert window.get_direction() == (Gtk.TextDirection.RTL if lang == 'ar' else Gtk.TextDirection.LTR)
                for key in KEYS:
                    label = labels[key]
                    assert label.get_text() == messages[lang][key]
                    assert label.get_line_wrap() and label.get_selectable()
                    assert label.get_allocated_width() > 0 and label.get_allocated_height() > 0
                assert labels['heading'].get_accessible().get_role().value_nick == 'heading'
                result.append(True)
                print('PASS GTK native window, text, direction, accessibility role', lang)
            finally:
                window.destroy()
            return False
        GLib.timeout_add(350, test)
        Gtk.main()
        if not result:
            raise SystemExit(1)
    else:
        Gtk.main()


if __name__ == '__main__':
    main()

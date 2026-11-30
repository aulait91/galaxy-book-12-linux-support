// Shift key appearance based on KDE Plasma Keyboard's ShiftKey.qml.
// SPDX-FileCopyrightText: 2026 Devin Lin <devin@kde.org>
// SPDX-License-Identifier: GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL

pragma ComponentBehavior: Bound

import QtQuick
import org.kde.plasma.keyboard.virtualkeyboard
import org.kde.plasma.keyboard.virtualkeyboard.components
import org.kde.plasma.keyboard.layouts.defaultplugin as Standard

KeyboardLayoutDefinition {
    textComposer: HangulTextComposer {}
    symbols: TabletSymbols {}
    numbers: Standard.Numbers {}
    digits: Standard.Digits {}
    dialpad: Standard.Dialpad {}

    KeyboardLayout {
        id: tabletLayout
        property bool manualShift: false

        Connections {
            target: tabletLayout.inputEngine

            function onShiftActiveChanged() {
                if (!tabletLayout.inputEngine?.shiftActive) {
                    tabletLayout.manualShift = false
                }
            }
        }

        function cycleShift() {
            const engine = tabletLayout.inputEngine
            if (!engine) {
                return
            }
            if (engine.capsLockActive) {
                engine.capsLockActive = false
                engine.shiftActive = false
            } else if (engine.shiftActive) {
                if (tabletLayout.manualShift) {
                    engine.capsLockActive = true
                }
                engine.shiftActive = false
            } else {
                engine.shiftActive = true
                tabletLayout.manualShift = true
            }
        }

        component TabletShiftKey: ActionKey {
            readonly property bool locked: tabletLayout.inputEngine?.capsLockActive ?? false
            readonly property bool shifted: tabletLayout.inputEngine?.shiftActive ?? false
            iconName: locked ? "keyboard-caps-locked-symbolic"
                             : shifted ? "keyboard-caps-enabled-symbolic" : "keyboard-caps-disabled-symbolic"
            displayText: ""
            functionKey: true
            secondaryStyle: true
            highlighted: locked || shifted
            onClicked: tabletLayout.cycleShift()
        }

        component Letter: Key {
            required property string latin
            required property string jamo
            property string shiftedJamo: jamo
            readonly property bool korean: VirtualKeyboard.inputEngine?.textComposer?.inputMode === "hangul"
            key: latin.toUpperCase().charCodeAt(0)
            text: korean ? (uppercased ? shiftedJamo : jamo) : (uppercased ? latin.toUpperCase() : latin)
            alternativeKeys: (korean && jamo !== shiftedJamo ? [jamo, shiftedJamo] : []).concat(smallText ? [smallText] : [])
        }

        KeyboardRow {
            Letter { latin: "q"; jamo: "ㅂ"; shiftedJamo: "ㅃ"; smallText: "1" }
            Letter { latin: "w"; jamo: "ㅈ"; shiftedJamo: "ㅉ"; smallText: "2" }
            Letter { latin: "e"; jamo: "ㄷ"; shiftedJamo: "ㄸ"; smallText: "3" }
            Letter { latin: "r"; jamo: "ㄱ"; shiftedJamo: "ㄲ"; smallText: "4" }
            Letter { latin: "t"; jamo: "ㅅ"; shiftedJamo: "ㅆ"; smallText: "5" }
            Letter { latin: "y"; jamo: "ㅛ"; smallText: "6" }
            Letter { latin: "u"; jamo: "ㅕ"; smallText: "7" }
            Letter { latin: "i"; jamo: "ㅑ"; smallText: "8" }
            Letter { latin: "o"; jamo: "ㅐ"; shiftedJamo: "ㅒ"; smallText: "9" }
            Letter { latin: "p"; jamo: "ㅔ"; shiftedJamo: "ㅖ"; smallText: "0" }
            BackspaceKey { weight: 110 }
        }

        KeyboardRow {
            FillerKey { weight: 40 }
            Letter { latin: "a"; jamo: "ㅁ"; smallText: "@" }
            Letter { latin: "s"; jamo: "ㄴ"; smallText: "#" }
            Letter { latin: "d"; jamo: "ㅇ"; smallText: "$" }
            Letter { latin: "f"; jamo: "ㄹ"; smallText: "&" }
            Letter { latin: "g"; jamo: "ㅎ"; smallText: "*" }
            Letter { latin: "h"; jamo: "ㅗ"; smallText: "(" }
            Letter { latin: "j"; jamo: "ㅓ"; smallText: ")" }
            Letter { latin: "k"; jamo: "ㅏ"; smallText: "'" }
            Letter { latin: "l"; jamo: "ㅣ"; smallText: "\"" }
            EnterKey { weight: 170 }
        }

        KeyboardRow {
            TabletShiftKey {}
            Letter { latin: "z"; jamo: "ㅋ"; smallText: "%" }
            Letter { latin: "x"; jamo: "ㅌ"; smallText: "-" }
            Letter { latin: "c"; jamo: "ㅊ"; smallText: "+" }
            Letter { latin: "v"; jamo: "ㅍ"; smallText: "=" }
            Letter { latin: "b"; jamo: "ㅠ"; smallText: "/" }
            Letter { latin: "n"; jamo: "ㅜ"; smallText: ";" }
            Letter { latin: "m"; jamo: "ㅡ"; smallText: ":" }
            Key { key: Qt.Key_Comma; text: uppercased ? "!" : ","; smallText: "!"; alternativeKeys: ["!"] }
            Key { key: Qt.Key_Period; text: uppercased ? "?" : "."; smallText: "?"; alternativeKeys: ["?"] }
            TabletShiftKey { weight: 110 }
        }

        KeyboardRow {
            SymbolModeKey { weight: 105 }
            ChangeLanguageKey { weight: 105 }
            InputModeKey {
                weight: 105
                displayText: "한/영"
                modes: [{value: "hangul", label: "한"}, {value: "latin", label: "A"}]
            }
            TabletSpaceKey { weight: 490 }
            SymbolModeKey { weight: 150 }
            HideKeyboardKey { weight: 155 }
        }
    }
}

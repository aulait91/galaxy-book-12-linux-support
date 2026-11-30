// SPDX-FileCopyrightText: 2026 Devin Lin <devin@kde.org>
// SPDX-License-Identifier: GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL

import org.kde.plasma.keyboard.virtualkeyboard.components
import QtQuick

import org.kde.plasma.keyboard.virtualkeyboard

Key {
    key: Qt.Key_Space
    text: " "
    displayText: {
        const label = VirtualKeyboard.inputEngine ? Qt.locale(VirtualKeyboard.inputEngine.locale).nativeLanguageName : ""
        return label === "한국어" ? "" : label
    }
    noModifier: true
    showPreview: false
    textPixelSize: 24 * scaleHint
}

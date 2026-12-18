import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Item {
    id: root
    width: 1920
    height: 1080
    property string loginError: ""
    property int sessionIndex: 0
    property color cyan: "#78d2ff"
    property color paleIce: "#dff3ff"
    property color dimCyan: "#285a82"

    FontLoader {
        id: spaceNova
        source: "SpaceNova-6Rpd1.otf"
    }

    Image {
        anchors.fill: parent
        source: "background.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    // Left-aligned frosted cosmic login card so top-right singularity stays unobstructed
    Rectangle {
        id: panel
        width: Math.min(root.width - 64, 460)
        height: 520
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: Math.max(48, root.width * 0.08)
        radius: 14
        color: "#aa050c1a"
        border.color: root.cyan
        border.width: 1

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 32
            spacing: 14

            Text {
                id: clockText
                text: Qt.formatTime(new Date(), "hh:mm")
                color: "#ffffff"
                font.family: spaceNova.name
                font.pixelSize: 38
                Layout.alignment: Qt.AlignHCenter
                Timer {
                    interval: 1000
                    running: true
                    repeat: true
                    onTriggered: clockText.text = Qt.formatTime(new Date(), "hh:mm")
                }
            }

            Text {
                text: "INNTEGEROS // EVENT HORIZON"
                color: root.cyan
                font.family: spaceNova.name
                font.pixelSize: 12
                font.letterSpacing: 2
                Layout.alignment: Qt.AlignHCenter
            }

            Rectangle {
                Layout.fillWidth: true
                height: 1
                color: root.dimCyan
            }

            TextField {
                id: usernameField
                Layout.fillWidth: true
                Layout.preferredHeight: 44
                placeholderText: "USERNAME"
                selectByMouse: true
                color: root.paleIce
                placeholderTextColor: "#6d8fb0"
                font.family: spaceNova.name
                font.pixelSize: 13
                leftPadding: 14
                background: Rectangle {
                    color: "#cc030812"
                    border.color: usernameField.activeFocus ? root.cyan : root.dimCyan
                    border.width: usernameField.activeFocus ? 2 : 1
                    radius: 8
                }
                onAccepted: passwordField.forceActiveFocus()
            }

            TextField {
                id: passwordField
                Layout.fillWidth: true
                Layout.preferredHeight: 44
                placeholderText: "PASSWORD"
                echoMode: TextInput.Password
                selectByMouse: true
                color: root.paleIce
                placeholderTextColor: "#6d8fb0"
                font.family: spaceNova.name
                font.pixelSize: 13
                leftPadding: 14
                background: Rectangle {
                    color: "#cc030812"
                    border.color: passwordField.activeFocus ? root.cyan : root.dimCyan
                    border.width: passwordField.activeFocus ? 2 : 1
                    radius: 8
                }
                onAccepted: loginButton.clicked()
            }

            ComboBox {
                id: sessionBox
                Layout.fillWidth: true
                Layout.preferredHeight: 40
                model: sessionModel
                textRole: "name"
                currentIndex: root.sessionIndex
                enabled: sessionModel.count > 1
                font.family: spaceNova.name
                font.pixelSize: 12
                background: Rectangle {
                    color: "#cc030812"
                    border.color: root.dimCyan
                    radius: 8
                }
                contentItem: Text {
                    leftPadding: 14
                    text: sessionBox.displayText
                    color: root.paleIce
                    font: sessionBox.font
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideRight
                }
                onActivated: root.sessionIndex = currentIndex
            }

            Text {
                Layout.fillWidth: true
                visible: root.loginError.length > 0
                text: root.loginError
                color: "#ff7b8a"
                wrapMode: Text.Wrap
                font.family: spaceNova.name
                font.pixelSize: 11
                horizontalAlignment: Text.AlignHCenter
            }

            Button {
                id: loginButton
                Layout.fillWidth: true
                Layout.preferredHeight: 46
                text: "CROSS HORIZON  >"
                enabled: usernameField.text.length > 0 && passwordField.text.length > 0
                onClicked: {
                    root.loginError = ""
                    sddm.login(usernameField.text, passwordField.text, sessionBox.currentIndex)
                }
                contentItem: Text {
                    text: loginButton.text
                    color: loginButton.enabled ? "#030a14" : "#6d8fb0"
                    font.family: spaceNova.name
                    font.pixelSize: 13
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle {
                    radius: 8
                    color: loginButton.enabled ? root.cyan : "#102438"
                    border.color: root.cyan
                }
            }

            Item { Layout.fillHeight: true }

            RowLayout {
                Layout.fillWidth: true
                spacing: 12
                Button {
                    text: "REBOOT"
                    Layout.fillWidth: true
                    onClicked: sddm.reboot()
                    contentItem: Text {
                        text: parent.text
                        color: root.paleIce
                        font.family: spaceNova.name
                        font.pixelSize: 11
                        horizontalAlignment: Text.AlignHCenter
                    }
                    background: Rectangle { color: "#88030812"; border.color: root.dimCyan; radius: 6 }
                }
                Button {
                    text: "SHUTDOWN"
                    Layout.fillWidth: true
                    onClicked: sddm.powerOff()
                    contentItem: Text {
                        text: parent.text
                        color: root.paleIce
                        font.family: spaceNova.name
                        font.pixelSize: 11
                        horizontalAlignment: Text.AlignHCenter
                    }
                    background: Rectangle { color: "#88030812"; border.color: root.dimCyan; radius: 6 }
                }
            }
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.loginError = "AUTHENTICATION FAILED"
            passwordField.text = ""
            passwordField.forceActiveFocus()
        }
    }

    Component.onCompleted: {
        if (typeof userModel !== "undefined" && userModel.lastUser) {
            usernameField.text = userModel.lastUser
            passwordField.forceActiveFocus()
        } else {
            usernameField.forceActiveFocus()
        }
    }
}

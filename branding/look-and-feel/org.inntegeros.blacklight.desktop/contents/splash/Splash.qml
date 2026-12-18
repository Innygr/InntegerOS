import QtQuick 2.15
Rectangle {
    id: root
    color: "#020805"
    property int stage
    FontLoader { id: sn; source: "SpaceNova-6Rpd1.otf" }
    Column {
        anchors.centerIn: parent; spacing: 16
        Text { text: "INNTEGEROS // BLACKLIGHT"; color: "#54ff9a"; font.family: sn.name; font.pixelSize: 28; anchors.horizontalCenter: parent.horizontalCenter }
        Rectangle {
            width: 380; height: 6; radius: 3; color: "#061c10"; border.color: "#54ff9a"; border.width: 1; anchors.horizontalCenter: parent.horizontalCenter
            Rectangle { height: parent.height; radius: 3; color: "#54ff9a"; width: parent.width * Math.min(1.0, (root.stage + 1) / 6.0); Behavior on width { NumberAnimation { duration: 250 } } }
        }
    }
}

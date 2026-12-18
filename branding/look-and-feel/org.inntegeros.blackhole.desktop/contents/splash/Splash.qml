import QtQuick 2.15
Item {
    id: root
    property int stage
    FontLoader { id: sn; source: "SpaceNova-6Rpd1.otf" }
    Image { anchors.fill: parent; source: "background.png"; fillMode: Image.PreserveAspectCrop }
    Column {
        anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; anchors.leftMargin: parent.width * 0.08; spacing: 14
        Text { text: "INNTEGEROS // BLACK HOLE"; color: "#ffffff"; font.family: sn.name; font.pixelSize: 28 }
        Rectangle {
            width: 380; height: 6; radius: 3; color: "#44050c1a"; border.color: "#78d2ff"; border.width: 1
            Rectangle { height: parent.height; radius: 3; color: "#78d2ff"; width: parent.width * Math.min(1.0, (root.stage + 1) / 6.0); Behavior on width { NumberAnimation { duration: 250 } } }
        }
    }
}

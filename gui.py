from PyQt5.QtWidgets import QDialog, QVBoxLayout, QComboBox, QPushButton

class PortSelectionDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Выбор COM-порта")
        self.layout = QVBoxLayout()
        self.combo = QComboBox()
        self.refresh_ports()
        self.layout.addWidget(self.combo)
        self.channel_combo = QComboBox()
        self.channel_combo.addItems(["8", "12"])
        self.layout.addWidget(self.channel_combo)
        self.button = QPushButton("Старт")
        self.button.clicked.connect(self.accept)
        self.layout.addWidget(self.button)
        self.setLayout(self.layout)

    def refresh_ports(self):
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        self.combo.clear()
        for port in ports:
            self.combo.addItem(port.device)

    def get_selected_port(self):
        return self.combo.currentText()

    def get_channel_count(self):
        val = int(self.channel_combo.currentText())
        return {
            "ЭМГ": val,
            "ЭИ": val,
            "МТГ": val
        }
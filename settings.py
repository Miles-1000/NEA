import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtCharts import *
from PySide6.QtGui import *
from datetime import datetime, timedelta, date
from trading_ig import IGService
import trading_ig_config
from apscheduler.schedulers.background import BackgroundScheduler # type: ignore
import json

class settingsWindow(QMainWindow):
    def __init__(self):
        # Initialise
        super().__init__()
        self.setupGUI()
    
    def setupGUI(self):
        # Set central widget
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)
        self.mainLayout = QVBoxLayout(centralWidget)

        # Set title
        self.setWindowTitle("Settings")

        # Create text to explain size_input
        self.trade_size_text = QLabel("Trade size (minimum of 0.04 corresponds to ~£14 exposure PER TRADE):")

        # Create input for trade size
        self.size_input = QDoubleSpinBox()

        # Load preferences json file
        with open("preferences.json", "r") as f:
            preferences = json.load(f)

        self.size_input.setDecimals(2)        # Number of decimal places
        self.size_input.setRange(0.04, 1.0)   # Min / max
        self.size_input.setSingleStep(0.01)   # Arrow step
        self.size_input.setValue(preferences["trade_size"]) # Default value

        # API details inputs
        self.api_label = QLabel("API details:")

        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.api_key_input = QLineEdit()
        self.acc_type_input = QLineEdit()

        # Set placeholder text
        self.username_input.setPlaceholderText("Username")
        self.password_input.setPlaceholderText("Password")
        self.api_key_input.setPlaceholderText("API key")
        self.acc_type_input.setPlaceholderText("Account type")

        # Obscure sensitive details
        self.password_input.setEchoMode(QLineEdit.PasswordEchoOnEdit)
        self.api_key_input.setEchoMode(QLineEdit.PasswordEchoOnEdit)

        # API form layout
        self.api_form = QFormLayout()
        self.api_form.setHorizontalSpacing(10)
        self.api_form.setVerticalSpacing(12)

        self.api_form.addRow(QLabel("Username:"), self.username_input)
        self.api_form.addRow(QLabel("Password:"), self.password_input)
        self.api_form.addRow(QLabel("API Key:"), self.api_key_input)
        self.api_form.addRow(QLabel("Account Type:"), self.acc_type_input)

        # Update API Button
        self.update_api_button = QPushButton("Submit Details")
        self.update_api_button.clicked.connect(self.saveSettings)

        # Add elements to main layout
        self.mainLayout.addWidget(self.trade_size_text)
        self.mainLayout.addWidget(self.size_input)

        self.mainLayout.addSpacing(15)
        self.mainLayout.addWidget(self.api_label)
        self.mainLayout.addLayout(self.api_form)
        self.mainLayout.addSpacing(15)

        self.mainLayout.addWidget(self.update_api_button)

        self.mainLayout.addStretch()

    def saveSettings(self):
        # Updates ig service and trade size in trading_ig_config

        if (self.username_input.text() + self.password_input.text() + self.api_key_input.text() + self.acc_type_input.text()) != "":
            print(trading_ig_config.updateIGService(self.username_input.text(),
                                                    self.password_input.text(),
                                                    self.api_key_input.text(),
                                                    self.acc_type_input.text()))
        
        trading_ig_config.updateTradeSize(self.size_input.value())
        print(trading_ig_config.config.TRADE_SIZE)



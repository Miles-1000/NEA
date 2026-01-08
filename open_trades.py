import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtCharts import *
from PySide6.QtGui import *
from datetime import datetime, timedelta, date
from trading_ig import IGService
from trading_ig_config import config
import pprint
import threading
import time
from apscheduler.schedulers.background import BackgroundScheduler # type: ignore
import pandas

class OpenTradeWindow(QMainWindow):
    def __init__(self):
        # Initialise
        super().__init__()
        self.setupGUI()

        # Begin thread to refresh table
        t = threading.Thread(target=self.refreshLoop, daemon=True)
        t.start()


    def setupGUI(self):
        # Set central widget
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)
        self.mainLayout = QVBoxLayout(centralWidget)

        # Set title
        self.setWindowTitle("Open Trades")

        # Create table
        self.positionsTable = QTableView()

        self.positionsModel = QStandardItemModel(0, 4)
        self.positionsModel.setHorizontalHeaderLabels([
            "Direction", "Size", "Open Level", "Profit"
        ])  
        

        # Initialize table behaviour
        self.positionsTable.setModel(self.positionsModel)
        self.positionsTable.setSelectionBehavior(QTableView.SelectRows)
        self.positionsTable.setEditTriggers(QTableView.NoEditTriggers)
        self.positionsTable.horizontalHeader().setStretchLastSection(True)
        self.positionsTable.setSortingEnabled(True)


        # Add table to main layout
        self.mainLayout.addWidget(self.positionsTable)

    def calculate_profit(self, row):
        # Get needed information from pandas data frame
        open_level = row["level"]
        size = row["size"]
        contract_size = row["contractSize"]
        scaling = row.get("scalingFactor", 1)

        # Use bid price when buying and offer price when selling
        if row["direction"] == "BUY":
            current_price = row["bid"]
            profit = (current_price - open_level)
        else:
            current_price = row["offer"]
            profit = (open_level - current_price)

        # Calculate final profit
        return profit * size * contract_size * scaling


    def populateTradeTable(self):
        # Remove existing trades from table
        self.positionsModel.removeRows(0, self.positionsModel.rowCount())

        try:
            # Get open positions
            open_positions = config.ig_service.fetch_open_positions()
            pprint.pprint(open_positions)
        except:
            open_positions = pandas.DataFrame()

        print(open_positions.columns)
 
        for _, row in open_positions.iterrows():
            # Calculate profit
            profit = self.calculate_profit(row)

            # Create list of items
            items = []

            items.append(QStandardItem(str(row["direction"])))

            # Create size item and give value for sorting
            size_item = QStandardItem()
            size_item.setData(round(row["size"], 3), Qt.DisplayRole)
            items.append(size_item)

            # Create level item and give value for sorting
            level_item = QStandardItem()
            level_item.setData(round(row["level"], 3), Qt.DisplayRole)
            items.append(level_item)

            # Create profit item and give value for sorting
            profit_item = QStandardItem()
            profit_item.setData(round(profit, 3), Qt.DisplayRole)
            items.append(profit_item)

            # Append items as a row to table
            self.positionsModel.appendRow(items)

    def refreshLoop(self):
        # Populate initial table
        self.populateTradeTable()

        # Set next run to 15 seconds in the future
        next_run = datetime.now() + timedelta(seconds=15)

        # This loop should continue until the program is closed
        while True:
            now = datetime.now()
            # If the run is passed, set the next run
            if next_run <= now:
                next_run = now + timedelta(seconds=15)

            # Sleep until next run
            sleep_time = (next_run-now).total_seconds()
            time.sleep(sleep_time) 

            # Populate trade table
            print("Refreshing trade table")
            self.populateTradeTable()

            

        

import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtCharts import *
from PySide6.QtGui import *
from datetime import datetime, timedelta, date
from trading_ig import IGService
from trading_ig_config import config
import open_trades
import settings
import pprint
import threading
import time
from apscheduler.schedulers.background import BackgroundScheduler # type: ignore

class Display(QMainWindow):
    def __init__(self):
        super().__init__()
        self.IGCache = {}
        self.setupMainGUI()
        self.setupCandlestickChart()

    def setupMainGUI(self):
        self.setWindowTitle("Stock Market Trading Algorithm")

        # Setting central widget for QMainWindow 
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)
        self.mainLayout = QVBoxLayout()

        # Defining date buttons
        self.prevDateButton = QToolButton()
        self.prevDateButton.setArrowType(Qt.LeftArrow)

        self.nextDateButton = QToolButton()
        self.nextDateButton.setArrowType(Qt.RightArrow)
        
        self.prevDateButton.clicked.connect(lambda: self.changeDate(-1))
        self.nextDateButton.clicked.connect(lambda: self.changeDate(1))

        # Label to show date
        self.dateLabel = QLabel()

        # Center widgets
        self.dateLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Set layout for top controls
        controlsLayout = QHBoxLayout()

        controlsLayout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        controlsLayout.addWidget(self.prevDateButton)
        controlsLayout.addWidget(self.dateLabel)
        controlsLayout.addWidget(self.nextDateButton)
        controlsLayout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # Adding control layout to main
        self.mainLayout.addLayout(controlsLayout)
        centralWidget.setLayout(self.mainLayout)
    
    def setupCandlestickChart(self):
        # Initialise chart
        self.chart = QChart()
        self.chart.setTitle("S&P 500 Chart")

        self.candlestickChart = QCandlestickSeries()
        self.candlestickChart.setName("Stock Candlesticks")
        self.candlestickChart.setIncreasingColor(Qt.green)
        self.candlestickChart.setDecreasingColor(Qt.red)

        self.chart.addSeries(self.candlestickChart)

        # Configuring date ranges
        self.fetchDate = date.today()
        self.startDate = datetime.strptime(f"{self.fetchDate.strftime("%Y/%m/%d")} 14:30:00", "%Y/%m/%d %H:%M:%S")
        self.endDate = datetime.strptime(f"{self.fetchDate.strftime("%Y/%m/%d")} 19:00:00", "%Y/%m/%d %H:%M:%S")

        self.startDateTimestamp = int(self.startDate.timestamp())
        self.endDateTimestamp = int(self.endDate.timestamp())

        self.dateLabel.setText(datetime.strftime(self.startDate.date(), "%d/%m/%Y"))

        # Retrieve data using IG API        
        priceData = self.loadIGData("IX.D.SPTRD.DAILY.IP", "30Min", self.startDate, self.endDate)

        if priceData:
            minPrice, maxPrice = self.populateChart(priceData)
        else:
            minPrice, maxPrice = 0, 1

        # Configuring x axis
        self.xAxis = QDateTimeAxis()
        self.xAxis.setTitleText("Time")
        self.xAxis.setFormat("HH:mm")

        # Configuring y axis
        self.yAxis = QValueAxis()
        self.yAxis.setTitleText("Price")                
        self.yAxis.applyNiceNumbers()
        self.yAxis.setMinorTickCount(9)

        self.dynamicAxes(int(minPrice), int(maxPrice))
        
        # Adding axes to chart
        self.chart.addAxis(self.xAxis, Qt.AlignBottom)
        self.chart.addAxis(self.yAxis, Qt.AlignLeft)

        self.candlestickChart.attachAxis(self.xAxis)
        self.candlestickChart.attachAxis(self.yAxis)

        # View chart
        self.chartView = QChartView(self.chart)
        self.chartView.setRenderHint(QPainter.Antialiasing)

        # Configure layout
        self.mainLayout.addWidget(self.chartView)

    def loadIGData(self, epic, resolution, startDate, endDate):
        try:
            response = self.IGCache[(epic, resolution, startDate, endDate)]
            print("Could find from cache")
        except:
            try:
                response = config.ig_service.fetch_historical_prices_by_epic_and_date_range(epic,
                                                                                            resolution,
                                                                                            startDate.strftime("%Y-%m-%d %H:%M:%S"),
                                                                                            endDate.strftime("%Y-%m-%d %H:%M:%S"))
            except Exception as error:
                print(error)
                return False
            else:
                self.IGCache.update({(epic, resolution, startDate, endDate): response})
                print("Response", response)
                return response
        else:
            return response


    def populateChart(self, priceData):
        print("Analysis result: " + str(self.analysePrice(priceData)))

        self.candlestickChart.clear()
        
        askPrices = priceData['prices']['ask']

        minPrice = float('inf')
        maxPrice = float('-inf')

        # Iterate through database rows
        for time, price in askPrices.iterrows():
            # Create new candlestick
            candleStick = QCandlestickSet(
                open = price["Open"],
                high = (highPrice := price["High"]),
                low = (lowPrice := price["Low"]),
                close = price["Close"],
                timestamp = QDateTime.fromSecsSinceEpoch(int(datetime.strptime(str(time), "%Y-%m-%d %H:%M:%S").timestamp())).toMSecsSinceEpoch()
                )

            self.candlestickChart.append(candleStick)
            
            # Keep track of min & max prices
            minPrice = min(minPrice, lowPrice)
            maxPrice = max(maxPrice, highPrice)

        return minPrice, maxPrice

    def dynamicAxes(self, minPrice, maxPrice):
        # Dynamic x range
        xPadding = int(timedelta(minutes = 30).total_seconds())
        self.xAxis.setRange(QDateTime.fromSecsSinceEpoch(newStartTime := (self.startDateTimestamp - xPadding)), QDateTime.fromSecsSinceEpoch(newEndTime := (self.endDateTimestamp + xPadding)))
        self.xAxis.setTickCount((newEndTime - newStartTime) // (xPadding) + 1)
        
        # Dynamic y range
        yPadding = int((maxPrice - minPrice) * 0.1)
        self.yAxis.setRange(minPrice - yPadding, maxPrice + yPadding)
        self.yAxis.applyNiceNumbers()

    def buySP500(self, size):

        # Choose direction based on sign of trade size
        direc = "SELL" if size < 0 else "BUY"

        resp = config.ig_service.create_open_position(
            currency_code='GBP',            # Currency being spent
            direction=direc,                # BUY or SELL
            epic="IX.D.SPTRD.DAILY.IP",     # Epic for the S&P 500
            order_type='MARKET',            # MARKET (immediate) or other types (LIMIT, etc.)
            expiry='DFB',                   # expiry; 'DFB' is usually for daily-fund / standard indices — check market docs
            force_open='false',             # whether to force open an additional position
            guaranteed_stop='false',        # if you want a guaranteed stop (costs extra)
            size=abs(size),                 # position size (units/lots) — check market details for meaning of '1.0'
            level=None,
            limit_distance=None,
            limit_level=None,
            quote_id=None,
            stop_level=None,
            stop_distance=None,
            trailing_stop=None,
            trailing_stop_increment=None
        )
    
        return resp
    
    def analysePrice(self, priceData):
        # Fetches ask prices
        askPrices = priceData['prices']['ask']

        # Stores first and last price data
        firstPrice = askPrices.iloc[0]["Close"]
        lastPrice = askPrices.iloc[-1]["Close"]

        # Returns the boolean logic comparison, True if increasing or False if decreasing
        return (lastPrice > firstPrice)

    def buying_loop(self):
        print("Buying loop ran")

        # Open trades.txt, allowing appending and reading of file
        trades_txt_read = open("./trades.txt", "r")
        trades_txt_append = open("./trades.txt", "a")

        # Get timestamp of last trade and current timestamp
        list_of_trades = trades_txt_read.readlines()

        print(list_of_trades)

        # Initialise last trade
        last_trade = 0

        # If there is data in the trades.txt file, fetch the previous trade's timestamp
        if len(list_of_trades) > 0:
            last_trade = float(list_of_trades[-1])

        now = datetime.timestamp(datetime.now())
        print(last_trade)
        # Only execute trade if last trade more than half a day ago
        if (now - last_trade) > timedelta(hours=12).seconds:
            # Append current timestamp to file
            trades_txt_append.write("\n" + str(now))

            # Get price data
            priceData = self.loadIGData("IX.D.SPTRD.DAILY.IP", "30Min", self.startDate, self.endDate)

            if priceData:
                # If the price increases, sell the stock
                if self.analysePrice(priceData):
                    print("SELL S&P 500")
                    print(self.buySP500(-config.TRADE_SIZE))
                else:
                    # If the price decreases, buy the stock
                    print("BUY S&P 500")
                    print(self.buySP500(config.TRADE_SIZE))
        else:
            print("Couldn't buy - too recent")

        trades_txt_read.close()
        trades_txt_append.close()


    @Slot()
    def changeDate(self, sign):
        self.startDate += timedelta(days=1) * sign
        self.endDate += timedelta(days=1) * sign
        self.startDateTimestamp = int(self.startDate.timestamp())
        self.endDateTimestamp = int(self.endDate.timestamp())

        self.dateLabel.setText(datetime.strftime(self.startDate.date(), "%d/%m/%Y"))

        priceData = self.loadIGData("IX.D.SPTRD.DAILY.IP", "30Min", self.startDate, self.endDate)

        if priceData:
            minPrice, maxPrice = self.populateChart(priceData)
            self.dynamicAxes(minPrice, maxPrice)
        else:
            self.candlestickChart.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Create instance of the main class
    widget = Display()
    widget.resize(800, 600)
    widget.show() 

    # Create instance of settings window
    settings_window = settings.settingsWindow()
    settings_window.resize(800, 600)
    settings_window.show()

    # Create instance of open trades window
    trades_window = open_trades.OpenTradeWindow()
    trades_window.resize(800, 600)
    trades_window.show()

    # Schedule buying loop
    scheduler = BackgroundScheduler()
    scheduler.add_job(widget.buying_loop, 'cron', hour=18, minute=55)
    scheduler.start()

    # Handle closing the application
    sys.exit(app.exec())

import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtCharts import *
from PySide6.QtGui import *
from datetime import datetime, timedelta

class Display(QMainWindow):
    def __init__(self):
        super().__init__()

        ## Create GUI Elements
        self.setupMainGUI()
        self.setupCandlestickChart()

        
    def setupMainGUI(self):
        self.setWindowTitle("Stock Market Trading Algorithm")
        # Setting central widget for QMainWindow 
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)

        # Handle Layout
        self.mainLayout = QVBoxLayout()
        centralWidget.setLayout(self.mainLayout)
    
    def setupCandlestickChart(self):
        # Initialise chart
        self.chart = QChart()
        self.chart.setTitle("Example Chart")

        # Configure candlestick series
        self.candlestickChart = QCandlestickSeries()
        self.candlestickChart.setName("Stock Candlesticks")

        # Set candle colours
        self.candlestickChart.setIncreasingColor(Qt.green)
        self.candlestickChart.setDecreasingColor(Qt.red)

        self.chart.addSeries(self.candlestickChart)

        # Configuring axis ranges
        self.startDate = datetime.strptime("2024-01-10 14:30:00", "%Y-%m-%d %H:%M:%S")
        self.endDate = datetime.strptime("2024-01-10 19:00:00", "%Y-%m-%d %H:%M:%S")

        self.startDateTimestamp = int(self.startDate.timestamp())
        self.endDateTimestamp = int(self.endDate.timestamp())

        data = [
            (datetime.strptime("2024-01-10 14:30:00", "%Y-%m-%d %H:%M:%S").timestamp(), 130, 125, 150, 140)
        ]

        # Loop through dat and create candlestick for each item
        for timestamp, open_, high, low, close in data:
            candlestick = QCandlestickSet(open_, high, low, close, QDateTime.fromSecsSinceEpoch(int(timestamp)).toMSecsSinceEpoch())
            self.candlestickChart.append(candlestick)

        # Configuring x axis
        self.xAxis = QDateTimeAxis()
        self.xAxis.setTitleText("Time")
        self.xAxis.setFormat("HH:mm")

        # Configuring y axis
        self.yAxis = QValueAxis()
        self.yAxis.setTitleText("Price")  

        self.dynamicAxes(125, 155)

        #self.yAxis.applyNiceNumbers()
        self.yAxis.setMinorTickCount(9)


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

    def dynamicAxes(self, minPrice, maxPrice):
        # Dynamic x range
        xPadding = int(timedelta(minutes = 30).total_seconds())
        self.xAxis.setRange(QDateTime.fromSecsSinceEpoch(newStartTime := (self.startDateTimestamp - xPadding)), QDateTime.fromSecsSinceEpoch(newEndTime := (self.endDateTimestamp + xPadding)))
        self.xAxis.setTickCount((newEndTime - newStartTime) // (xPadding) + 1)
        
        # Dynamic y range
        yPadding = int((maxPrice - minPrice) * 0.1)
        self.yAxis.setRange(minPrice - yPadding, maxPrice + yPadding)
        self.yAxis.applyNiceNumbers()

    @Slot(int)
    def changeAlgo(self, index):
        pass


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = Display()
    widget.resize(800, 600)
    widget.show()
    sys.exit(app.exec())
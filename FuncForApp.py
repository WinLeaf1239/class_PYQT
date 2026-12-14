import sys
import datetime
import os

import pandas as pd
from PyQt6.QtWidgets import (QApplication, QButtonGroup, QWidget, QLineEdit, QPushButton,
                             QListWidget, QLabel, QGridLayout)


class Functions:
    def __init__(self):
        self.app = QApplication(sys.argv)  # обязательно раньше всех виджетов
        self.root = QWidget()
        self.grid = QGridLayout()
        self.listWidget = QListWidget()
        self.lineEdit = QLineEdit()
        self.pushButton = QPushButton('Добавить задачу')
        self.leftButton = QPushButton('<')
        self.rightButton = QPushButton('>')
        self.labelMonthAndYear = QLabel()
        self.buttonGroup = QButtonGroup(self.root)
        self.listButtons = []
        self.todayMonth = datetime.date.today().month
        self.todayYear = datetime.date.today().year

        self.createHeader()
        self.createWeekDays()
        self.createDateButtons()
        self.createTaskBlock()
        self.showMonth(0)  # показываем текущий месяц

    # ---------- создание окна (выполняется один раз) ----------

    def createHeader(self):
        self.leftButton.clicked.connect(lambda: self.showMonth(-1))
        self.rightButton.clicked.connect(lambda: self.showMonth(1))

        self.grid.addWidget(self.leftButton, 0, 0)
        self.grid.addWidget(self.labelMonthAndYear, 0, 3)
        self.grid.addWidget(self.rightButton, 0, 6)

    def createWeekDays(self):
        labelList = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС']
        for k in range(len(labelList)):
            self.grid.addWidget(QLabel(labelList[k]), 1, k)

    def createDateButtons(self):
        for i in range(42):  # 6 недель по 7 дней
            dateButton = QPushButton()
            dateButton.setCheckable(True)
            dateButton.clicked.connect(self.getInformationFromCsv)
            self.buttonGroup.addButton(dateButton)
            self.listButtons.append(dateButton)
            self.grid.addWidget(dateButton, i // 7 + 2, i % 7)

    def createTaskBlock(self):
        self.pushButton.clicked.connect(self.saveTextAndWriteIntoListWidget)

        self.grid.addWidget(self.listWidget, 8, 0, 3, 7)
        self.grid.addWidget(self.lineEdit, 11, 0, 1, 5)
        self.grid.addWidget(self.pushButton, 11, 5, 1, 2)

    # ---------- смена месяца ----------

    def showMonth(self, step: int):
        self.labelMonthAndYear.setText(self.changeMonths(step))
        self.fillCalendar()
        self.listWidget.clear()

    def changeMonths(self, step: int):
        self.todayMonth += step
        if self.todayMonth == 0:
            self.todayMonth = 12
            self.todayYear -= 1
        elif self.todayMonth == 13:
            self.todayMonth = 1
            self.todayYear += 1

        listMonths = ['Декабрь', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        return listMonths[self.todayMonth] + ' ' + str(self.todayYear)

    def fillCalendar(self):
        firstDay = datetime.date(self.todayYear, self.todayMonth, 1).weekday()

        monthDict = {0: 31, 1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}

        startMonth = [i for i in range(monthDict.get(self.todayMonth - 1) - firstDay + 1, monthDict.get(self.todayMonth - 1) + 1)]
        midMonth = [i for i in range(1, monthDict.get(self.todayMonth) + 1)]
        endMonth = [i for i in range(1, 43 - len(startMonth) - len(midMonth))]

        buttonList = startMonth + midMonth + endMonth

        self.buttonGroup.setExclusive(False)  # иначе нельзя снять выделение
        for i, button in enumerate(self.listButtons):
            button.setText(str(buttonList[i]))
            button.setEnabled(len(startMonth) <= i < len(startMonth) + len(midMonth))
            button.setProperty('date', f'{self.todayYear}-{self.todayMonth}-{buttonList[i]}')
            button.setChecked(False)
        self.buttonGroup.setExclusive(True)

    # ---------- задачи ----------

    def saveTextAndWriteIntoListWidget(self):
        dateButton = self.buttonGroup.checkedButton()
        text = self.lineEdit.text().strip()
        if dateButton is None or not text:  # не выбрана дата или пустая задача
            return

        df = pd.DataFrame({'Date': [dateButton.property('date')], 'Text': [text]})
        df.to_csv('dateText.csv', index=False, mode="a", header=not os.path.isfile("dateText.csv"))
        self.lineEdit.clear()
        self.getInformationFromCsv()

    def getInformationFromCsv(self):
        self.listWidget.clear()
        dateButton = self.buttonGroup.checkedButton()
        if dateButton is None or not os.path.isfile('dateText.csv'):
            return

        df = pd.read_csv('dateText.csv', dtype=str)
        for text in df[df['Date'] == dateButton.property('date')]['Text']:
            self.listWidget.addItem(text)

    # ---------- запуск ----------

    def run(self):
        self.root.setLayout(self.grid)
        self.root.resize(400, 400)
        self.root.show()
        sys.exit(self.app.exec())
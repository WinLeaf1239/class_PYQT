# ======================================================================
#  КАЛЕНДАРЬ С ЗАДАЧАМИ НА PyQt6
#
#  КАК ПЕРЕНОСИЛСЯ КОД ИЗ ОБЫЧНОГО В КЛАСС
#
#  РАНЬШЕ весь код лежал в основном файле и выполнялся сверху вниз:
#
#      listWidget = QListWidget()                  # обычная переменная
#      for k in range(0, len(labelList)):          # код прямо в файле
#          ...
#
#  ТЕПЕРЬ всё лежит внутри класса Functions.
#
#  Класс - это "чертёж": он описывает, какие данные есть у программы
#  и что она умеет делать.
#  Объект - это то, что построено по чертежу:  func = Functions()
#  Метод - это функция, которая находится внутри класса.
#
#  ПРАВИЛА ПЕРЕНОСА:
#
#  1) Переменная, нужная в нескольких местах, получает приставку self.
#         было:   listWidget = QListWidget()
#         стало:  self.listWidget = QListWidget()
#
#  2) Переменная, нужная только внутри одного метода, остаётся без self.
#         например: labelList, firstDay, buttonList
#
#  3) Куски кода, идущие подряд, стали отдельными методами:
#         кнопки-стрелки и заголовок   ->  createHeader
#         цикл с ПН, ВТ, СР...         ->  createWeekDays
#         цикл с кнопками дат          ->  createDateButtons
#         список, ввод, кнопка         ->  createTaskBlock
#         setLayout, show, exec        ->  run
#
#  4) У каждого метода первым параметром стоит self - это сам объект.
#     Пишем его только при объявлении, при вызове Python подставит сам:
#         объявление:  def showMonth(self, step):
#         вызов:       self.showMonth(1)
#
#  5) Раньше виджеты передавались в функцию параметрами:
#         func.getInformationFromCsv(buttonGroup.checkedButton(), listWidget)
#     Теперь метод сам берёт их через self:
#         self.getInformationFromCsv()
# ======================================================================

import sys        # запуск и завершение программы
import datetime   # работа с датами
import os         # проверка, существует ли файл

import pandas as pd   # чтение и запись CSV-файла
from PyQt6.QtWidgets import (QApplication, QButtonGroup, QWidget, QLineEdit, QPushButton,
                             QListWidget, QLabel, QGridLayout)


class Functions:
    # __init__ - особый метод: выполняется САМ, когда пишут Functions().
    # Здесь создаётся всё, с чем программа будет работать дальше.
    def __init__(self):
        self.app = QApplication(sys.argv)  # обязательно раньше всех виджетов
        self.root = QWidget()              # главное окно
        self.grid = QGridLayout()          # сетка: элементы кладутся по строкам и столбцам
        self.listWidget = QListWidget()    # список задач
        self.lineEdit = QLineEdit()        # поле для ввода задачи
        self.pushButton = QPushButton('Добавить задачу')
        self.leftButton = QPushButton('<')     # предыдущий месяц
        self.rightButton = QPushButton('>')    # следующий месяц
        self.labelMonthAndYear = QLabel()      # надпись вида "Декабрь 2026"
        self.buttonGroup = QButtonGroup(self.root)  # в группе выбрана только одна дата
        self.listButtons = []                       # здесь будут все 42 кнопки дат

        # Месяц и год, которые СЕЙЧАС ПОКАЗАНЫ на экране.
        # Сначала это сегодняшние, потом их меняют стрелки.
        self.todayMonth = datetime.date.today().month
        self.todayYear = datetime.date.today().year

        # Строим окно по частям (каждая часть - свой метод)
        self.createHeader()
        self.createWeekDays()
        self.createDateButtons()
        self.createTaskBlock()
        self.showMonth(0)  # показываем текущий месяц (0 = никуда не листать)

    # ==================================================================
    #  СОЗДАНИЕ ОКНА (выполняется один раз)
    # ==================================================================

    def createHeader(self):
        # connect означает: "когда кнопку нажмут, выполни вот это".
        # lambda откладывает вызов до нажатия. Без неё showMonth(-1)
        # выполнился бы сразу, при запуске программы.
        self.leftButton.clicked.connect(lambda: self.showMonth(-1))
        self.rightButton.clicked.connect(lambda: self.showMonth(1))

        # addWidget(что, строка, столбец). Нумерация начинается с 0.
        self.grid.addWidget(self.leftButton, 0, 0)
        self.grid.addWidget(self.labelMonthAndYear, 0, 3)
        self.grid.addWidget(self.rightButton, 0, 6)

    def createWeekDays(self):
        labelList = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС']
        for k in range(len(labelList)):  # k = 0, 1, ... 6
            self.grid.addWidget(QLabel(labelList[k]), 1, k)  # строка 1, столбец k

    def createDateButtons(self):
        # Кнопки создаются ОДИН РАЗ и пока пустые.
        # Числа на них напишет fillCalendar.
        for i in range(42):  # 6 недель по 7 дней
            dateButton = QPushButton()
            dateButton.setCheckable(True)  # кнопка может оставаться нажатой
            # Без скобок: передаём сам метод, он вызовется при клике
            dateButton.clicked.connect(self.getInformationFromCsv)
            self.buttonGroup.addButton(dateButton)
            self.listButtons.append(dateButton)  # ВАЖНО: без этого листать будет нечего
            # i // 7 - номер недели, i % 7 - день недели.
            # +2, потому что строки 0 и 1 заняты заголовком и днями недели.
            self.grid.addWidget(dateButton, i // 7 + 2, i % 7)

    def createTaskBlock(self):
        self.pushButton.clicked.connect(self.saveTextAndWriteIntoListWidget)

        # addWidget(что, строка, столбец, сколько строк занять, сколько столбцов)
        self.grid.addWidget(self.listWidget, 8, 0, 3, 7)
        self.grid.addWidget(self.lineEdit, 11, 0, 1, 5)
        self.grid.addWidget(self.pushButton, 11, 5, 1, 2)

    # ==================================================================
    #  ПЕРЕЛИСТЫВАНИЕ МЕСЯЦЕВ
    #
    #  Цепочка:  нажали стрелку -> showMonth -> changeMonths
    #                                        -> fillCalendar
    #
    #  Главная идея: кнопки НЕ удаляются и НЕ создаются заново.
    #  Те же самые 42 кнопки получают новые числа.
    # ==================================================================

    def showMonth(self, step: int):
        # step: -1 назад, 1 вперёд, 0 остаться на месте
        # 1) меняем месяц и сразу пишем новый заголовок
        self.labelMonthAndYear.setText(self.changeMonths(step))
        # 2) переписываем числа на кнопках
        self.fillCalendar()
        # 3) убираем задачи прошлой выбранной даты
        self.listWidget.clear()

    def changeMonths(self, step: int):
        self.todayMonth += step
        if self.todayMonth == 0:       # листали назад из января
            self.todayMonth = 12       # получаем декабрь
            self.todayYear -= 1        # прошлого года
        elif self.todayMonth == 13:    # листали вперёд из декабря
            self.todayMonth = 1        # получаем январь
            self.todayYear += 1        # следующего года

        # Первый 'Декабрь' нужен, чтобы номер месяца совпадал с позицией
        # в списке (счёт в списке идёт с 0, а месяцы с 1).
        listMonths = ['Декабрь', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        return listMonths[self.todayMonth] + ' ' + str(self.todayYear)

    def fillCalendar(self):
        # ГЛАВНЫЙ МЕТОД: составляет дни для показанного месяца.
        #
        # Календарь - это 42 клетки, которые делятся на три части:
        #   [конец прошлого месяца] [весь текущий месяц] [начало следующего]
        #
        # Пример для декабря 2026:
        #   [30]                    [1, 2, ... 31]        [1, 2, ... 10]
        #   1 число                 31 число              10 чисел  = 42

        # ШАГ 1. На какой день недели выпадает 1-е число.
        # weekday(): 0 = понедельник, 1 = вторник, ... 6 = воскресенье.
        # Это же число показывает, сколько клеток ПЕРЕД 1-м числом.
        firstDay = datetime.date(self.todayYear, self.todayMonth, 1).weekday()

        # ШАГ 2. Сколько дней в каждом месяце: {номер месяца: дней}.
        # Ключ 0 - это декабрь перед январём. Год всегда невисокосный.
        monthDict = {0: 31, 1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}

        # ШАГ 3. Три части календаря.
        # range(a, b) даёт числа от a до b-1, поэтому справа везде +1.

        # Последние firstDay дней прошлого месяца.
        # Декабрь 2026: в ноябре 30 дней, firstDay = 1 -> [30]
        # Январь 2027:  в декабре 31 день, firstDay = 4 -> [28, 29, 30, 31]
        # Февраль 2027: firstDay = 0 (понедельник)      -> пусто
        startMonth = [i for i in range(monthDict.get(self.todayMonth - 1) - firstDay + 1, monthDict.get(self.todayMonth - 1) + 1)]
        # Все дни текущего месяца: от 1 до последнего
        midMonth = [i for i in range(1, monthDict.get(self.todayMonth) + 1)]
        # Начало следующего месяца: столько, сколько не хватает до 42
        endMonth = [i for i in range(1, 43 - len(startMonth) - len(midMonth))]

        buttonList = startMonth + midMonth + endMonth  # склеиваем в один список из 42 чисел

        # ШАГ 4. Переносим числа на кнопки.
        # Обычно в группе нельзя снять выделение, поэтому правило временно выключаем.
        self.buttonGroup.setExclusive(False)  # иначе нельзя снять выделение
        # enumerate даёт сразу и номер кнопки i, и саму кнопку
        for i, button in enumerate(self.listButtons):
            button.setText(str(buttonList[i]))  # пишем число
            # Активны только клетки текущего месяца:
            # они идут после startMonth и до конца midMonth
            button.setEnabled(len(startMonth) <= i < len(startMonth) + len(midMonth))
            # Прячем в кнопке полную дату (например 2026-12-5), чтобы задачи
            # 5 декабря не появлялись 5 ноября. У серых кнопок эта дата
            # неточная, но они выключены и не используются.
            button.setProperty('date', f'{self.todayYear}-{self.todayMonth}-{buttonList[i]}')
            button.setChecked(False)  # снимаем старое выделение
        self.buttonGroup.setExclusive(True)  # снова можно выбрать только одну

    # ==================================================================
    #  ЗАДАЧИ
    # ==================================================================

    def saveTextAndWriteIntoListWidget(self):
        dateButton = self.buttonGroup.checkedButton()  # нажатая дата или None
        text = self.lineEdit.text().strip()            # текст без пробелов по краям
        if dateButton is None or not text:  # не выбрана дата или пустая задача
            return                          # выходим, ничего не делая

        # Таблица из одной строки: дата и текст
        df = pd.DataFrame({'Date': [dateButton.property('date')], 'Text': [text]})
        # mode="a" - дописать в конец файла.
        # header - названия столбцов пишем, только если файла ещё нет.
        df.to_csv('dateText.csv', index=False, mode="a", header=not os.path.isfile("dateText.csv"))
        self.lineEdit.clear()          # очищаем поле ввода
        self.getInformationFromCsv()   # обновляем список на экране

    def getInformationFromCsv(self):
        self.listWidget.clear()  # сначала убираем старое
        dateButton = self.buttonGroup.checkedButton()
        if dateButton is None or not os.path.isfile('dateText.csv'):
            return  # дата не выбрана или задач ещё не было

        df = pd.read_csv('dateText.csv', dtype=str)  # всё читаем как текст
        # Берём строки с нужной датой, из них - столбец Text
        for text in df[df['Date'] == dateButton.property('date')]['Text']:
            self.listWidget.addItem(text)

    # ==================================================================
    #  ЗАПУСК
    # ==================================================================

    def run(self):
        self.root.setLayout(self.grid)  # отдаём сетку окну
        self.root.resize(400, 400)      # начальный размер
        self.root.show()                # показываем окно
        # app.exec() ждёт действий пользователя, пока окно не закроют
        sys.exit(self.app.exec())
# Домашнее задание 2. Гомоку (крестики-нолики) в консоли
import argparse
import json
import string
from pathlib import Path
from typing import NamedTuple

# Константы
EMPTY = '·'
X = 'X'
O = 'O'
NEXT = {X: O, O: X}             # чей ход после этого камня
WIN_MARK = {X: 'V', O: 'Q'}     # как показывать камни победной цепочки
SIZE = 15                       # размер поля по умолчанию
WIN = 5                         # длина победной цепочки по умолчанию
SIZES = range(3, 26, 2)         # допустимые размеры: нечетные от 3 до 25
WINS = range(3, 6)              # допустимые длины цепочки: от 3 до 5
LETTERS = string.ascii_uppercase
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))   # горизонталь, вертикаль, две диагонали
AUTO_FILE = 'autosave.json'
HELP = '''Команды (буквы ячеек и камней можно писать любым регистром):
  q         - выход без сохранения
  sq        - сохранить игру и выйти, при запуске без параметров игра продолжится
  ?         - эта справка
  =         - новая игра, в центре ставится X
  -         - отменить последний ход (центральный X не отменяется)
  -N        - отменить N последних ходов, N от 1 до числа сделанных ходов
  b2        - ход в ячейку: буква колонки и номер строки в пределах поля
  b2 o      - поставить в ячейку указанный камень: x или o
  s имя     - сохранить игру в файл имя.json
  l имя     - загрузить игру из файла имя.json
  l         - показать имена сохраненных игр
  Несколько команд пишутся через ; например: a1;b2;-2
Параметры запуска:
  -s число  - размер поля, нечетное число от 3 до 25 (по умолчанию 15)
  -w число  - длина победной цепочки, от 3 до 5 (по умолчанию 5)'''


def file_path(name):
    return Path(name if name.endswith('.json') else f'{name}.json')


def saved_names():
    names = sorted(path.stem for path in Path('.').glob('*.json') if path.name != AUTO_FILE)
    return f'Сохраненные игры: {", ".join(names)}' if names else 'Сохраненных игр нет'


def find_chain(line, win):
    """Номера ячеек первой цепочки из win одинаковых камней в линии или []"""
    count = 0
    for i, cell in enumerate(line):
        count = count + 1 if i > 0 and cell == line[i - 1] else 1
        if cell in (X, O) and count == win:
            return list(range(i - win + 1, i + 1))
    return []


class Move(NamedTuple):
    row: int        # номер строки, с 0 снизу
    col: int        # номер колонки, с 0 слева
    stone: str


class Desk:
    def save(self, name):
        path = file_path(name)
        data = {'size': self.size, 'win': self.win, 'turn': self.turn,
                'cells': [''.join(row) for row in self.cells],
                'history': [list(move) for move in self.history]}
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        return path

    @staticmethod
    def load(name):
        path = file_path(name)
        if not path.exists():
            raise ValueError(f'Нет файла {path}')
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            desk = Desk(data['size'], data['win'])
            desk.cells = [list(row) for row in data['cells']]
            desk.history = [Move(*move) for move in data['history']]
            desk.turn = data['turn']
        except (json.JSONDecodeError, KeyError, TypeError):
            raise ValueError(f'Файл {path} не похож на сохраненную игру') from None
        size_ok = len(desk.cells) == desk.size and all(len(row) == desk.size for row in desk.cells)
        cells_ok = all(cell in (EMPTY, X, O) for row in desk.cells for cell in row)
        if not (size_ok and cells_ok and desk.history and desk.turn in (X, O)):
            raise ValueError(f'Файл {path} испорчен')
        desk.win_line = desk.find_win_line()
        return desk

    @staticmethod
    def restore_auto(use_auto):
        path = Path(AUTO_FILE)
        if not path.exists():
            return None
        try:
            return Desk.load(AUTO_FILE) if use_auto else None
        except ValueError as error:
            print(f'Автосохранение не загружено: {error}')
        finally:
            path.unlink()

    def __init__(self, size=SIZE, win=WIN):
        if size not in SIZES or win not in WINS or win > size:
            raise ValueError(f'Недопустимое поле {size}*{size} с цепочкой {win}')
        self.size = size
        self.win = win
        self.start()

    def to_cell(self, name):
        letter, number = name[:1].upper(), name[1:]
        if letter not in LETTERS[:self.size] or not number.isdecimal() or not 1 <= int(number) <= self.size:
            raise ValueError(f'Нет ячейки {name}: нужна буква A-{LETTERS[self.size - 1]} и число 1-{self.size}')
        return int(number) - 1, LETTERS.index(letter)

    def to_name(self, row, col):
        return f'{LETTERS[col]}{row + 1}'

    def info(self):
        return f'Сейчас: поле {self.size}*{self.size}, победная цепочка {self.win}, ходит {self.turn}'

    def last_move(self):
        move = self.history[-1]
        return f'{self.to_name(move.row, move.col)} {move.stone}'

    def show(self):
        marked = {(move.row, move.col) for move in self.win_line}
        width = len(str(self.size))
        letters = ' ' * (width + 1) + ' '.join(LETTERS[:self.size])
        rows = []
        for r in reversed(range(self.size)):
            cells = [WIN_MARK[cell] if (r, c) in marked else cell for c, cell in enumerate(self.cells[r])]
            rows.append(f'{r + 1:>{width}} {" ".join(cells)} {r + 1}')
        print(letters)
        print(*rows, sep='\n')
        print(letters)

    def start(self):
        center = self.size // 2
        self.cells = [[EMPTY] * self.size for _ in range(self.size)]
        self.cells[center][center] = X
        self.history = [Move(center, center, X)]
        self.turn = O
        self.win_line = []

    def undo(self, count):
        can_undo = len(self.history) - 1
        if can_undo == 0:
            raise ValueError('Нечего отменять: на поле только центральный X')
        if not 1 <= count <= can_undo:
            raise ValueError(f'Нельзя отменить {count}: сделано ходов после центрального X - {can_undo}')
        for _ in range(count):
            move = self.history.pop()
            self.cells[move.row][move.col] = EMPTY
        self.turn = NEXT[self.history[-1].stone]
        self.win_line = []

    def move(self, name, stone=None):
        if self.win_line:
            raise ValueError('Партия уже выиграна: новая игра =, отмена хода -')
        row, col = self.to_cell(name)
        stone = self.turn if stone is None else stone.upper()
        if stone not in (X, O):
            raise ValueError(f'Нет камня {stone}: можно только X или O')
        if self.cells[row][col] != EMPTY:
            raise ValueError(f'Ячейка {self.to_name(row, col)} уже занята')

        self.cells[row][col] = stone
        self.history.append(Move(row, col, stone))
        self.turn = NEXT[stone]
        self.win_line = self.find_win_line()
        if self.win_line:
            return f'Победа {stone}: ' + ' '.join(self.to_name(m.row, m.col) for m in self.win_line)
        return ''

    def find_win_line(self):
        # Победа может появиться только на линиях через последний ход,
        # и только в пределах win-1 ячеек от него, поэтому остальное поле не смотрим
        last = self.history[-1]
        for dr, dc in DIRECTIONS:
            line = []
            for k in range(1 - self.win, self.win):
                r, c = last.row + k * dr, last.col + k * dc
                if 0 <= r < self.size and 0 <= c < self.size:
                    line.append(Move(r, c, self.cells[r][c]))
            chain = find_chain([move.stone for move in line], self.win)
            if chain:
                return [line[i] for i in chain]
        return []


def main(size, win, use_auto):
    desk = Desk.restore_auto(use_auto) or Desk(size, win)
    while True:
        try:
            desk.show()
            text = input(f'[{desk.last_move()}] >> ')
            for command in text.split(';'):
                message = ''
                match command.split():
                    case []: pass
                    case ['q']: return
                    case ['sq']: return desk.save(AUTO_FILE)     # сохранить и выйти
                    case ['?']: message = f'{HELP}\n{desk.info()}'
                    case ['=']: desk.start()
                    case ['-']: desk.undo(1)
                    case [minus] if minus[0] == '-' and minus[1:].isdecimal(): desk.undo(int(minus[1:]))
                    case ['s', name]: message = f'Игра сохранена в файл {desk.save(name)}'
                    case ['l']: message = saved_names()
                    case ['l', name]: desk = Desk.load(name)
                    case [cell]: message = desk.move(cell)
                    case [cell, stone]: message = desk.move(cell, stone)
                    case _: message = f'Неизвестная команда "{command.strip()}", справка: ?'
                if message:
                    print(message)
        except ValueError as error:
            print(f'Ошибка: {error}')
        except OSError as error:
            print(f'Ошибка файла {error.filename}: {error.strerror}')
        except (EOFError, KeyboardInterrupt):
            print('\nВыход')
            return


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Гомоку (крестики-нолики) в консоли')
    parser.add_argument('-s', type=int, help='размер поля, нечетное число от 3 до 25 (по умолчанию 15)')
    parser.add_argument('-w', type=int, help='длина победной цепочки, от 3 до 5 (по умолчанию 5)')
    args = parser.parse_args()
    size = SIZE if args.s is None else args.s
    win = WIN if args.w is None else args.w
    if size not in SIZES:
        parser.error(f'размер поля {size} недопустим: нужно нечетное число от 3 до 25')
    if win not in WINS:
        parser.error(f'длина цепочки {win} недопустима: нужно число от 3 до 5')
    if win > size:
        parser.error(f'цепочка {win} не поместится на поле {size}*{size}')
    main(size, win, args.s is None and args.w is None)

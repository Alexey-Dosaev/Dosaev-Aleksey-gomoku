# Тесты к игре Гомоку. Запуск: pytest
from gomoku import Desk, find_chain


def test_logic_1():
    # (длина цепочки, набор ячеек на одной линии, есть ли победная цепочка)
    cases = [
        (4, ' X·XXXX·X', True),
        (5, ' X·XXXX·X', False),
        (5, '·XOOOOOX·', True),
        (5, '····OOOOXXXXX', True),
        (3, 'XXX', True),
        (3, 'XX·X', False),
        (3, '·····', False),
        (5, 'XXXXOOOO', False),
        (5, 'OXOXOXOXO', False),
        (4, '·OOOO', True),
        (5, 'XXXXXX', True),
        (3, 'XO', False),
        (5, '', False),
    ]
    for win, line, expected in cases:
        assert bool(find_chain(line, win)) == expected, (win, line)


def load_field(desk, rows):
    """Загрузить поле из строк: первая строка - верхняя, как на экране"""
    desk.cells = [list(row) for row in reversed(rows)]
    desk.win_line = []


def test_logic_2():
    # (поле, ячейка хода, камень хода, ожидаемое сообщение от игры)
    cases = [
        (['·····',
          '·····',
          'XXX··',
          'OOO··',
          '·····'], 'D3', 'X', 'Победа X: A3 B3 C3 D3'),
        (['·····',
          '·····',
          '·O·X·',
          '·O·X·',
          '·O·X·'], 'B4', 'O', 'Победа O: B1 B2 B3 B4'),
        (['·····',
          '·····',
          '··X··',
          '·XO··',
          'XO·O·'], 'D4', 'X', 'Победа X: A1 B2 C3 D4'),
        (['·····',
          '·····',
          '··O··',
          'X··O·',
          'XX·XO'], 'b4', 'o', 'Победа O: E1 D2 C3 B4'),
        (['·····',
          '·····',
          '·····',
          '·····',
          'XX·X·'], 'C1', 'X', 'Победа X: A1 B1 C1 D1'),
        (['·····',
          '·····',
          'XX··O',
          '·····',
          '·····'], 'C3', 'X', ''),
        (['·····',
          '·····',
          '··X··',
          '·····',
          '·····'], 'c3', 'O', 'Ячейка C3 уже занята'),
        (['·····',
          '·····',
          '·····',
          '·····',
          '·····'], 'F1', 'X', 'Нет ячейки F1: нужна буква A-E и число 1-5'),
    ]
    desk = Desk(5, 4)
    for field, cell, stone, expected in cases:
        load_field(desk, field)
        try:
            message = desk.move(cell, stone)
        except ValueError as error:
            message = str(error)
        assert message == expected, (field, cell, stone)

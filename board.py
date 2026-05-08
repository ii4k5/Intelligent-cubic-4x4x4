class Board:
    def __init__(self):
        self.size = 4
        # 0 = empty, 1 = HUMAN, -1 = AI
        self.board = [[[0 for _ in range(self.size)]
                        for _ in range(self.size)]
                        for _ in range(self.size)]

    # تنفيذ حركة
    def make_move(self, z, y, x, player):
        self.board[z][y][x] = player

    # التراجع عن حركة
    def undo_move(self, z, y, x):
        self.board[z][y][x] = 0

    # الأماكن الفاضية
    def get_available_moves(self):
        moves = []
        for z in range(self.size):
            for y in range(self.size):
                for x in range(self.size):
                    if self.board[z][y][x] == 0:
                        moves.append((z, y, x))
        return moves

    # فحص الفوز
    def check_win(self, player):
        lines = []

        # داخل كل طبقة
        for z in range(self.size):
            # الصفوف
            for y in range(self.size):
                lines.append([self.board[z][y][x] for x in range(self.size)])
            # الأعمدة
            for x in range(self.size):
                lines.append([self.board[z][y][x] for y in range(self.size)])
            # مائل داخل الطبقة
            lines.append([self.board[z][i][i] for i in range(self.size)])
            lines.append([self.board[z][i][self.size-1-i] for i in range(self.size)])

        # عبر Z
        for y in range(self.size):
            for x in range(self.size):
                lines.append([self.board[z][y][x] for z in range(self.size)])
            lines.append([self.board[i][y][i] for i in range(self.size)])
            lines.append([self.board[i][y][self.size-1-i] for i in range(self.size)])

        # مائل في XZ
        for x in range(self.size):
            lines.append([self.board[i][i][x] for i in range(self.size)])
            lines.append([self.board[i][self.size-1-i][x] for i in range(self.size)])

        # المائل الكبير 3

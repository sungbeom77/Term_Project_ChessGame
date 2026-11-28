# 마지막 수정 2025.12.02(화)

# 다른 PC에서 .py파일 실행시 pip명령어로 설치해야 하는 거 : pillow + tkinter + chess
# pip install pillow / pip instal tkinter / pip install chess
import tkinter as tk
import chess
from PIL import Image, ImageTk, ImageDraw
from tkinter import messagebox
import random

"""==========================================================="""
import os
import sys

def resource_path(relative_path):
    """ PyInstaller 환경에서 리소스의 절대 경로를 얻는 함수 """
    try:
        # PyInstaller로 패키징된 경우
        base_path = sys._MEIPASS
    except Exception:
        # 일반 .py 파일로 실행될 경우
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)
"""==========================================================="""

tooltip_window = None # 특수 룰 설명 툴팁용 전역변수 (에러 방지용)
rules_window_instance = None # 룰 설명 창 중복 생성 방지용 전역 변수

# 기물 점수표 (일반적인 체스 가치 점수 + 점수를 더 많이 받으려는 쪽으로 움직이게 유도)
piece_values = {
    chess.PAWN: 10,
    chess.KNIGHT: 30,
    chess.BISHOP: 30,
    chess.ROOK: 50,
    chess.QUEEN: 90,
    chess.KING: 900}

def evaluate_board(board): 
    """체스판의 점수를 계산 (백: 양수, 흑: 음수 점수 기반 작동)"""
    score = 0 # 초기 점수 = 0
    for square in chess.SQUARES: # 체스판의 모든 칸(0~63)을 하나씩 확인
        piece = board.piece_at(square) # 칸마다 무슨 기물이 있는지 스캔

        if piece: # 기물이 있다면
            value = piece_values.get(piece.piece_type, 0) # 해당 기물의 점수를 상단 딕셔너리에서 가져옴
            if piece.color == chess.WHITE: # 백의 기물이라면
                score += value # 점수 +
            else: # 흑의 기물이라면 
                score -= value # 점수 -
    return score # 점수 반환하고 함수 종료

def minimax(board, depth, maximizing_player):
    """미니맥스 알고리즘: 몇 수 앞을 내다보고 최선의 수를 찾음"""
    if depth == 0 or board.is_game_over(): # 게임이 끝났다면 
        return evaluate_board(board) # 위 메서드 실행(점수 계산)하고 끝냄

    if maximizing_player: # 백의 차례일 때의 시뮬레이션
        max_eval = -float('inf') # 최댓값을 찾기 위해, 초기값을 가장 작은 수(-무한대)로 설정
        for move in board.legal_moves: # 현재 둘 수 있는 모든 수를 하나씩 스캔
            board.push(move) # 가상으로 한번 씩 돌려봄
            eval = minimax(board, depth - 1, False) # 다음 턴은 흑의 차례이므로 딥스를 1 줄이고 minimax호출
            board.pop() # 한 수 되돌리기
            max_eval = max(max_eval, eval) # 지금까지 적용한 수 중 가장 큰 점수를 기억
        return max_eval
    
    else: # 흑의 차례일 때의 시뮬레이션 (로직은 위와 같음)
        min_eval = float('inf') 
        for move in board.legal_moves:
            board.push(move)
            eval = minimax(board, depth - 1, True)
            board.pop()
            min_eval = min(min_eval, eval)
        return min_eval

def get_best_move(board, depth=2):
    """현재 보드 상태에서 AI(흑)가 둘 최선의 수를 반환"""
    best_move = None # 최적의 수를 저장하는 변수
    min_eval = float('inf') # 흑은 점수를 최소화해야 함
    
    legal_moves = list(board.legal_moves) # 현재 둘 수 있는 모든 수를 리스트로 저장
    random.shuffle(legal_moves) # 셔플을 통해 같은 점수라면 무작위성을 부여 (매번 똑같은 게임 방지)

    for move in legal_moves: # 섞인 수들을 하나씩 꺼내서 검토
        board.push(move) # 가상으로 수를 둠
        eval = minimax(board, depth - 1, True) 
        board.pop()

        if eval < min_eval: # 만약 이번에 계산한 점수(eval)가 지금까지 찾은 최솟값(min_eval)보다 더 작다면, 흑 입장에서 더 유리한 상황을 발견한 것
            min_eval = eval # 최적의 수(점수로 변환된 형태)를 저장
            best_move = move # 점수->최적의 수로 변수에 저장
            
    return best_move # 최종적으로 판단된 수를 반환

def toggle_depth(app, button):
    """AI 난이도를 1 <-> 2 로 변경하고 버튼 텍스트를 업데이트"""
    if app.ai_depth == 1:
        app.ai_depth = 2
        button.config(text="🤖 AI: Lv.2", fg="blue")
        messagebox.showinfo("난이도 변경", "AI 난이도가 [보통(Lv.2)]으로 설정되었습니다.")
    elif app.ai_depth == 2:
        app.ai_depth = 3
        button.config(text="🤖 AI: Lv.3", fg="red")
        messagebox.showinfo("난이도 변경", "AI 난이도가 [어려움(Lv.3)]으로 설정되었습니다.")
    else:  # app.ai_depth == 3
        app.ai_depth = 1
        button.config(text="🤖 AI: Lv.1", fg="green")
        messagebox.showinfo("난이도 변경", "AI 난이도가 [쉬움(Lv.1)]으로 설정되었습니다.")

def create_circle(size, color=(0, 255, 0, 128)): # 초록색 반투명 원 생성(이동 가능한 위치 표시)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0)) # 투명한 배경 생성
    draw = ImageDraw.Draw(img) #도형 그려주는 객체 생성
    draw.ellipse((0, 0, size, size), fill=color) #(0,0)에서 (size,size)까지의 영역에 원 그리기
    return ImageTk.PhotoImage(img) #Pillow 이미지 객체는 Tkinter에서 바로 사용할 수 없기 때문에 ImggeTK로 반환값 설정

def create_red_circle(size, color=(255, 0, 0, 128)): #체크 당했을 때 붉은 원 생성 
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0)) 
    draw = ImageDraw.Draw(img) 
    draw.ellipse((0, 0, size, size), fill=color) 
    return ImageTk.PhotoImage(img)

def on_close(): # 게임을 종료하시겠습니까?
    if messagebox.askyesno("종료 확인", "종료하시겠습니까?"):
        window.destroy() # 메인 창 닫기 및 프로그램 종료
    return

def reset_game(app): # 게임 리셋버튼 
    if messagebox.askyesno("게임 리셋 확인", "게임을 처음부터 다시 시작하시겠습니까?"):
        app.game = chess.Board() # 새 체스판 객체 생성
        app.selected_square = None # 선택된 칸 초기화
        app.possible_moves = [] # 이동 가능한 위치 비우가(에러 방지용)
        app.draw_board()
        app.update_status() # 리셋 후 상태 업데이트
    return

def show_rules_ui(): # 간단한 룰 설명 UI
    global rules_window_instance

    # 중복 생성 방지 체크 + 창이 이미 있다면 종료
    if rules_window_instance is not None:
        rules_window_instance.lift()
        return # 리턴문이 있어야 중복 생성 안됨
    
    rules_window = tk.Toplevel()
    rules_window_instance = rules_window # 새로 만든 창을 전역 변수에 저장

    rules_window.title("체스 게임 룰")
    rules_window.attributes('-topmost', True) # 룰 창을 항상 최상단에 유지
    rules_window.resizable(False, False) # 창 확대 버튼 + 드래그로 확대,축소 방지

    def on_rules_window_close(): # 창 닫기 시 전역 변수 초기화 함수 정의 => 룰 설명창 중복 생성 방지 함수
        global rules_window_instance
        rules_window_instance.destroy()
        rules_window_instance = None # 창이 닫힐 때 전역 변수 초기화

    rules_window.protocol("WM_DELETE_WINDOW", on_rules_window_close) # 창 닫기 버튼 또는 destroy() 사용시 호출

    rules_text = (
        "--체스 기본 룰--\n\n"
        "1. 각 말은 정해진 방식으로 움직이며, 상대 말을 잡을 수 있습니다.\n"
        "2. 상대방의 킹을 잡을 수 있는 위치(체크)에 두는 것을 금지합니다.\n"
        "3. 체크메이트 시 승리합니다.")
     
    tk.Label(
        rules_window, 
        text=rules_text, 
        justify=tk.CENTER, # 창 중앙에 텍스트 정렬
        padx=10, pady=10).pack(fill=tk.X) # 창 중앙에 텍스트 정렬

    special_rule_button = tk.Button(
        rules_window, 
        text="특수 룰이 궁금하신가요?",
        padx=10, pady=5)

    special_rules_text = (
        "--주요 특수 룰--\n"
        "1. 앙파상(En Passant): 폰이 2칸 이동했을 때, 다음 턴에만 잡을 수 있는 특수 행마.\n"
        "2. 캐슬링(Castling): 킹과 룩이 동시에 움직이는 특수 행마.\n"
        "3. 프로모션(Promotion): 폰이 맨 끝 줄에 도달하면 퀸, 룩 등으로 승격됩니다.")

    special_rule_button.pack(pady=10)
    special_rule_button.bind( # 마우스 이벤트를 버튼에 바인딩 + 마우스가 버튼 위에 올라갔을 때 툴팁 표시
        "<Enter>", 
        lambda a: show_tooltip(special_rule_button, special_rules_text))
    special_rule_button.bind( # 마우스가 버튼에서 벗어났을 때 툴팁 숨기기
        "<Leave>", 
        lambda a: hide_tooltip())

    tk.Button(rules_window, text="닫기", command=on_rules_window_close).pack(pady=5) #닫기버튼

def show_tooltip(widget, text):
    global tooltip_window # 툴팁 여러개 뜨는거 방지용 전역 변수
    
    if tooltip_window: # 이미 설명창이 있다면 닫기
        tooltip_window.destroy()
        tooltip_window = None

    # 마우스 위치 기준으로 툴팁 창 위치 계산
    x = widget.winfo_rootx() + widget.winfo_width()
    y = widget.winfo_rooty()

    tooltip_window = tk.Toplevel(widget) #라이브러리 사용해서 창 생성
    tooltip_window.wm_overrideredirect(True) # 윈도우 테두리, 제목 표시줄, 닫기 버튼 제거
    tooltip_window.attributes('-topmost', True) # 툴팁 레이어가 맨앞으로
    tooltip_window.wm_geometry(f"+{x+5}+{y+5}") # 위치 설정 (+5는 버튼 옆에 여백 추가)

    label = tk.Label(
        tooltip_window, 
        text=text,
        background="#ffffe0", 
        relief=tk.SOLID, ###
        borderwidth=1,
        font=("Arial", 9)
    )
    label.pack(padx=5, pady=5)

def hide_tooltip(): #특수 룰 설명창 숨기기
    global tooltip_window
    if tooltip_window:
        tooltip_window.destroy()
        tooltip_window = None

def undo(app): # 한 수 되돌리기 기능 함수
    if not app.game.move_stack: # stack이 없을 경우 pop도 실행 불가
        messagebox.showinfo("정보", "더 이상 되돌릴 수가 없습니다.")
        return
    
    app.game.pop() # 가장 최근 수를 제거 (되돌리기)
    app.selected_square = None # 사용자가 선택한 말의 위치를 저장 후 초기화
    app.possible_moves = [] # 이동 가능한 위치 저장
    app.draw_board() # 원 이미지를 메모리에 저장해주는 인스턴스 변수
    app.update_status() # 빨간 원 이미지 저장용 인스턴스 변수 (이번주에 새로 추가)

class ChessGUI: #게임 메인 GUI클래스 정의
    def __init__(self, master, status_label):
        self.master = master #tkinter의 루트 윈도우(혹은 Frame/TopLevel 등 상위 위젯)를 멤버 변수로 저장
        self.status_label = status_label # 상태 표시줄 프레임 저장
        self.game = chess.Board() # 체스판 객체 생성

        self.canvas = tk.Canvas(master, width=320, height=320, bg="white") #체스판 크기 지정(차후에 바꿀 예정)
        self.canvas.pack(expand=True, fill="both") #캔버스를 화면에 배치+창 크기 반응형으로 변경

        self.selected_square = None # 사용자가 선택한 말의 위치를 저장 후 초기화
        self.possible_moves = []  # 이동 가능한 위치 저장

        self.circle_images = {}  # 원 이미지를 메모리에 저장해주는 인스턴스 변수
        self.red_circle_images = {} # 빨간 원 이미지 저장용 인스턴스 변수
        self.yellow_circle_images = {}  # [추가] 마지막 이동 표시용 노란 원 저장소

        self.ai_depth = 1 # AI난이도 디폴트값 = 1

        self.canvas.bind("<Button-1>", self.on_click) #클릭 발생시 함수 실행
        self.canvas.bind("<Configure>", self.on_resize) #창 크기가 바뀌면 체스판 다시 그리게 하기

        # 폴더에서 이미지 불러오기
        self.raw_images = {
            "K": Image.open(resource_path("White_King.png")),
            "Q": Image.open(resource_path("White_Queen.png")),
            "R": Image.open(resource_path("White_Rook.png")),
            "B": Image.open(resource_path("White_Bishop.png")),
            "N": Image.open(resource_path("White_Knight.png")),
            "P": Image.open(resource_path("White_Pawn.png")),
            "k": Image.open(resource_path("Black_King.png")),
            "q": Image.open(resource_path("Black_Queen.png")),
            "r": Image.open(resource_path("Black_Rook.png")),
            "b": Image.open(resource_path("Black_Bishop.png")),
            "n": Image.open(resource_path("Black_Knight.png")),
            "p": Image.open(resource_path("Black_Pawn.png"))}
        
        #image_path = resource_path(f"images/w_{filename}")
        #self.piece_images = {} #이미지 생성시 오류 방지용으로 빈 딕셔너리 생성

        self.draw_board()
        self.update_status()

    def ai_move(self): # AI가 동작 중일 때 실행되는 함수
        """AI가 수를 계산하고 둡니다."""
        # 계산 중임을 알림
        self.status_label.config(text="🤖 생각 중입니다...", fg="purple")
        self.master.update() # 화면 갱신

        # depth = ai의 수준 정도
        best_move = get_best_move(self.game, self.ai_depth) 
        self.master.update()

        if best_move: # 최적의 수일 경우 실행
            self.game.push(best_move)
            self.draw_board()
            self.update_status()
            # AI가 프로모션을 했다면 자동으로 퀸으로 바뀜 (python-chess 기본 동작)
            # 만약 킹이 체크 당했다면 소리나 시각적 효과 추가 가능
        else:
            return

    def update_status(self): # 표시줄에 메시지 업로드 해주는 함수
        if self.game.turn == chess.WHITE:
            turn_color = "백 (White)"
            turn_symbol = "⚪"
        else:
            turn_color = "흑 (Black)"
            turn_symbol = "⚫"

        message = ""

        if self.game.is_checkmate():
            # 체크메이트 시 메시지
            winner_color = "흑 (Black)" if self.game.turn == chess.WHITE else "백 (White)"
            message = f"🎉 체크메이트! {winner_color}의 승리입니다!"
            self.status_label.config(fg="red", font=("Arial", 10, "bold"))

        elif self.game.is_stalemate():
            # 스테일메이트 (무승부) 시 메시지
            message = "🤝 --스테일메이트(Stalemate)-- 무승부입니다."
            self.status_label.config(fg="blue", font=("Arial", 10, "bold"))
            
        elif self.game.is_check():
            # 체크 상태 시 메시지
            message = f"⚠️ {turn_symbol} 체크 상태입니다. 킹을 지키세요!"
            self.status_label.config(fg="orange", font=("Arial", 10, "bold"))

        elif self.game.is_game_over():
            # 기타 무승부(ex. 50수 규칙, 3회 동형 반복 등)
            message = "🤝 게임 종료 - 무승부 규칙에 의해 종료되었습니다."
            self.status_label.config(fg="blue", font=("Arial", 10, "bold"))

        else:
            # 일반적인 턴 상태 시 메시지
            message = f"{turn_symbol} **{turn_color}** 의 차례입니다. ({self.game.fullmove_number}번째 수)"
            self.status_label.config(fg="black", font=("Arial", 10, "normal"))

        self.status_label.config(text=message)

    def draw_board(self): #체스판그림(8x8)
        self.canvas.delete("all") #캔버스에 새로 그려진것 초기화

        width = self.canvas.winfo_width() #가로폭 크기를 픽셀단위로 가져오기
        height = self.canvas.winfo_height() #(세로폭)
        size = max(1, min(width, height) // 8) #체스 말 이미지 크기가 0이 될 경우 생기는 오류를 위해 최소 크기 지정

        offset_x = (width - size*8) // 2 #윈도우 중앙에 체스판이 오도록 정렬(가로)
        offset_y = (height - size*8) // 2 #(세로 정렬)

        # 현재 칸 크기에 맞는 이미지로 리사이즈
        self.piece_images = {}
        for symbol, pil_img in self.raw_images.items(): # 출력해야 하는 이미지의 수 만큼 순회
            resized_img = pil_img.resize((size, size), Image.LANCZOS) # 이미지 리사이즈
            self.piece_images[symbol] = ImageTk.PhotoImage(resized_img)
        # draw_board가 호출될 때마다 새로운 이미지 생성 PhotoImage는 참조 유지 필요

        # 판 그리기 (x1,y1)=각 칸의 왼쪽 위, (x2,y2)=각 칸의 오른쪽 아래
        for row in range(8): #이중 반복문으로 8x8 생성
            for col in range(8):
                color = "white" if (row + col) % 2 == 0 else "gray"
                x1 = offset_x + col*size # 열 번호만큼 오른쪽으로 이동
                y1 = offset_y + row*size # 행 번호만큼 아래로 이동
                x2 = offset_x + (col+1)*size # 칸 더한 위치까지 (가로)
                y2 = offset_y + (row+1)*size # (세로)
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black") # 체스 말 이미지가 없을 경우 알파벳으로 말 생성

        """가장 최근에 둔 수를 노란 반투명 원으로 표시"""
        if self.game.move_stack: # 게임 기록이 하나라도 있다면
            last_move = self.game.peek() # 가장 최근에 둔 수를 가져옴
            # 출발지(from)와 도착지(to) 두 곳에 표시
            for move_square in [last_move.from_square, last_move.to_square]: # 출발지부터 도착지까지
                row, col = divmod(move_square, 8) # 체스 라이브러리의 칸 번호(0~63)를 GUI의 해당 칸으로 변환
                x = offset_x + col*size + size//2 # 해당 칸 중앙 x,y좌표의 픽셀 칸을 계산(어디에 있는지)
                y = offset_y + row*size + size//2
                
                # 노란색 반투명 원 생성
                highlight_color = (255, 255, 0, 128) 

                # 사이즈에 맞는 이미지가 없으면 생성 (캐싱)
                if size not in self.yellow_circle_images:
                    self.yellow_circle_images[size] = create_circle(size, color=highlight_color)
                
                highlight_img = self.yellow_circle_images[size]
                self.canvas.create_image(x, y, image=highlight_img, anchor="center")

        if self.game.is_check(): # 현재 턴의 킹이 체크 상태인지 확인
            king_square = self.game.king(self.game.turn) # 현재 턴의 킹 위치를 가져옴
            if king_square is not None: #로직은 말 그리는 로직과 같음
                row, col = divmod(king_square, 8)
                x = offset_x + col*size + size//2
                y = offset_y + row*size + size//2
                
                circle_size = size # 킹 칸 전체를 덮도록 칸 크기만큼 원 크기 설정

                if circle_size not in self.red_circle_images: # 상단에 정의되어 있는 함수 호출
                    self.red_circle_images[circle_size] = create_red_circle(circle_size, color=(255, 0, 0, 128))
                red_circle_img = self.red_circle_images[circle_size] # 킹 위에 빨간 원을 그려 체크 상태 표시 (다른 말보다 먼저 그려져서 말 밑에 깔리도록)
                self.canvas.create_image(x, y, image=red_circle_img, anchor="center")

        # 선택된 말이 있을 때 이동가능한 위치 계산하고 이를 표시해줌
        for move in self.possible_moves: #리스트에 저장된 모든 chess.move 객체를 한번씩 반복
    
            to_square = move.to_square # to.square = 도착점 => 도착 지점을 0~63 사이의 칸 번호로 변환 
            row, col = divmod(to_square, 8) #칸 번호를 (행,열)0~7로 변환
            x = offset_x + col*size + size//2 # offset_x = 체스판 시작점의 X좌표 / col*size 몇 번째 열인지에 따른 누적 거리/ 칸의 중앙으로 이동하기 위해 칸 크기의 절반을 더함
            y = offset_y + row*size + size//2 # 바로 윗줄의 세로버전

            circle_size = size // 2

            if circle_size not in self.circle_images: # self.circle_images에 이미지가 없다면 아래 줄에서 새로 이미지를 생성해 저장한다.
                self.circle_images[circle_size] = create_circle(circle_size, color=(0, 255, 0, 128)) # self.circle_images는 크기별로 원 이미지를 저장하는 딕셔너리
            circle_img = self.circle_images[circle_size] # 딕셔너리에서 만든 이미지 불러오기
            self.canvas.create_image(x, y, image=circle_img, anchor="center")

        # 말 그리기
        for square in chess.SQUARES:
            piece = self.game.piece_at(square)

            if piece:
                row, col = divmod(square, 8)
                x = offset_x + col*size + size//2
                y = offset_y + row*size + size//2
                
                symbol = piece.symbol()
                if symbol in self.piece_images: # anchor="center"로 중앙 정렬, 이미지가 칸에 딱 맞게
                    self.canvas.create_image(x, y, image=self.piece_images[symbol], anchor="center") # 체스 말 이미지 불러오기
                else:
                    self.canvas.create_text(x, y, text=symbol, font=("Arial", size // 2)) # 이미지가 생기지 않을 경우 알파벳 문자 생성용으로 사용

    def on_click(self, event): # 체스말 클릭시 생기는 일 구현
        # 게임 종료(체크메이트, 스테일메이트, 무승부 등) 시 모든 클릭 무시 + 나머지 로직 중지
        if self.game.is_game_over():
            return

        width = self.canvas.winfo_width() # 캔버스 가로,세로 크기 정하기
        height = self.canvas.winfo_height()
        size = min(width, height) // 8 # 그릴 한 칸의 크기

        offset_x = (width - size*8) // 2 # 체스판을 그리기 시작할 좌상단 시작점 구하기
        offset_y = (height - size*8) // 2

        if not (offset_x <= event.x < offset_x + size*8 and offset_y <= event.y < offset_y + size*8): # 클릭 좌표를 입력받고 체스판 밖에서 클릭했다면
            return  # 아무것도 반환하지 않음으로 체스판 밖에서 발생한 클릭 무시

        col = (event.x - offset_x) // size #클릭된 좌표에서 체스판 시작점(공백 생기는 부분만큼) 뺀 후에, 몇번째 칸인지 계산
        row = (event.y - offset_y) // size
        square = chess.square(col, row) #체스판 위치(0~63을 행,열로)변환

        if self.selected_square is None: #말이 선택되지 않았을 경우
            piece = self.game.piece_at(square)  #클릭된 칸에 말이 있는지 확인 후, 있다면 말의 정보를 가져옴
            # 자기 차례 말만 선택 가능 (white/black 구분)
            if piece and ( #두 가지 조건 체크 >> 현재 클릭된 말이 자기 차례의 말인지 확인하는 조건문
                (piece.color and self.game.turn) or #검은색 차례에 검은색을 골랐을 경우
                (not piece.color and not self.game.turn) #흰색 차례에 흰색 말을 골랐을 경우
            ): 
                self.selected_square = square #유효하다면 그 말이 있는 칸의 위치를 저장하는 인스턴스 변수 적용
                # 해당 말의 이동 가능한 위치 계산
                self.possible_moves = [move for move in self.game.legal_moves if move.from_square == square] #파이썬 체스 라이브러리에서 가져온 모든 유효한 수
                self.draw_board()

        else: #말이 선택되었다면 실행
            move = chess.Move(self.selected_square, square) # 이동할 칸으로 Move 객체 생성 (프로모션 정보 없음) 
            
            # 이동 가능한 프로모션 Move가 있는지 확인
            # self.possible_moves 목록에서 현재 square로 이동하며 promotion 속성이 있는 Move가 있는지 검사
            promotion_moves_to_target = [
                m for m in self.possible_moves
                if m.to_square == square and m.promotion is not None]

            if promotion_moves_to_target: # 프로모션이 필요한 움직임이므로, 다이얼로그를 띄워 기물을 선택
                self.pawn_transformation(self.selected_square, square) # 다이얼로그가 움직임을 처리하므로, 여기서 초기화나 재그리기는 하지 않고 함수를 종료 (return)
                return 
                
            elif move in self.game.legal_moves: # 합법적인 움직임이라면
                self.game.push(move) # 체스판에 반영
                self.selected_square = None # 불가능한 움직임이면 선택한 말 초기화
                self.possible_moves = [] # 이동 가능한 움직임 표시하는거 초기화
                self.draw_board()
                self.update_status() # 턴이 넘어갔거나 움직임이 완료된 후 상태 업데이트

                # 사용자가 백(White)이라면, 흑(Black) 차례에 AI 가동
                if not self.game.is_game_over() and self.game.turn == chess.BLACK: # 게임이 끝나지 않았고, AI의 턴이라면
                    self.master.after(100, self.ai_move) # UI가 멈추지 않도록 0.1초 뒤에 AI 함수 실행

            self.selected_square = None # 불가능한 움직임이면 선택한 말 초기화
            self.possible_moves = [] # 이동 가능한 움직임 표시하는거 초기화
            self.draw_board()
            self.update_status() # 턴이 넘어갔거나 움직임이 완료된 후 상태 업데이트

    def on_resize(self, event):
        self.draw_board()

    # 창 확대 버튼 못누르게 할 예정
    def promotion(self, from_square, to_square, piece_type, dialog): # 폰 프로모션 함수
        dialog.destroy() # 프로모션 창 닫기
        promotion_move = chess.Move(from_square, to_square, promotion=piece_type) # 폰이 변신한 기물에 대한 Move객체 생성

        if promotion_move in self.game.legal_moves:
            self.game.push(promotion_move) # 이동 적용

        self.selected_square = None # 다음 이동을 위해 선택 초기화 + 체스보드 다시 그리기
        self.possible_moves = []
        self.update_status() # 프로모션 완료 후 상태 업데이트
        self.draw_board()

    def pawn_transformation(self, from_square, to_square): # 폰 승격기능
        dialog = tk.Toplevel(self.master) # 승격할 기물 고르는 창 띄우기
        dialog.wm_overrideredirect(True) # 창 상단 표시줄 제거
        dialog.title("폰 프로모션") # 창 상단 표시줄이 제거되었으므로 실제로는 작동하지 않음
        dialog.attributes('-topmost', True)

        dialog.grab_set() # 변신할 기물 고르기 전까지 체스보드 임의 조장 방지용으로 고정
        dialog.protocol("WM_DELETE_WINDOW", lambda: None) # 프로모션 기물 고르기 전까지 창 안닫히게 해주기
        tk.Label(dialog, text="승급할 기물을 선택하세요:", padx=10, pady=10).pack()

        promotion_pieces = { # 퀸, 룩, 비숍, 나이트 중 하나로 프로모션
            "Q": chess.QUEEN, 
            "R": chess.ROOK,
            "B": chess.BISHOP, 
            "N": chess.KNIGHT}

        is_white = self.game.turn == chess.WHITE # 백의 턴인지 확인하고 boolean을 변수에 저장 True면 백, False면 흑의 턴
        button_frame = tk.Frame(dialog, relief=tk.RIDGE, bd=2) # 기물 선택 버튼 4개 전용 컨테이너 
        button_frame.pack(pady=10) 

        for symbol_key, piece_type in promotion_pieces.items(): # 현재 턴의 색상에 맞는 이미지 심볼 딕셔너리(백 = Q, 흑 = q)의 키와 값을 모두 순회 
            piece_symbol = symbol_key if is_white else symbol_key.lower() # 백=대문자 / 흑=소문자로 등록되었으므로 흑의 턴이면 소문자로 변경
            image_ref = self.piece_images.get(piece_symbol) # 프로모션 창에 말 이미지 불러오기
            
            if image_ref: # 버튼 생성 시, 이미지를 사용하거나 텍스트를 사용
                button = tk.Button( # 이미지 파일이 존재한다면 프로모션 창에 이미지 불러옴
                    button_frame,
                    image=image_ref,
                    command=lambda p=piece_type: self.promotion(from_square, to_square, p, dialog))
            else:
                button = tk.Button( # 이미지 파일 불러오기에 실패했다면 알파벳 이미지로 대체
                    button_frame,
                    text=symbol_key,
                    width=5,
                    height=2,
                    command=lambda p=piece_type: self.promotion(from_square, to_square, p, dialog))
            button.pack(side=tk.LEFT, padx=5) # 버튼끼리 간격 조절

        dialog.update_idletasks() # 다이얼로그를 화면 중앙에 배치
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'+{x}+{y}') # 크기는 자동으로 조절되므로 위치만 지정

if __name__ == "__main__": #메인함수같은거
    window = tk.Tk()
    window.title("ChessGame")
    window.iconphoto(False, tk.PhotoImage(file=resource_path("icon_image.png"))) #아이콘 이미지 불러오기

    # 상태 표시줄 Frame 생성 
    status_bar_frame = tk.Frame(window, height=30, bg="#e2e2e2", bd=1, relief=tk.SUNKEN) # 높이, 배경색, 테두리 스타일 지정
    status_bar_frame.pack(side=tk.BOTTOM, fill=tk.X) # 윈도우 하단에 배치하고 가로로 꽉 채우기

    # 상태 표시 메시지용 Label 추가
    status_label = tk.Label(
        status_bar_frame, 
        text="게임 시작!", # 초기 텍스트
        anchor="w", 
        bg="#e2e2e2", # Frame과 동일하게 설정
        fg="black")
    
    status_label.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)

    aapp = ChessGUI(window, status_label) # GUI클래스 불러오기

    # 첫 번째 버튼: 게임 리셋
    reset_button = tk.Button(
        status_bar_frame, 
        text="🔄 Reset",     
        command=lambda: reset_game(aapp), # app 인스턴스를 함수에 전달
        relief=tk.RAISED,
        padx=5)
    
    # 두 번째 버튼: 룰 설명
    rules_button = tk.Button(
        status_bar_frame, 
        text="Rule❓",
        command=show_rules_ui, 
        relief=tk.RAISED,
        padx=5)

    # 세 번째 버튼: 한 수 되돌리기
    undo_button = tk.Button(
        status_bar_frame, 
        text="↶ Undo",
        command=lambda: undo(aapp), # 새로 만든 함수 연결
        relief=tk.RAISED,
        padx=5)
    
    # (추가) 네 번째 버튼: AI 난이도 조절 (디폴트=1)
    depth_button = tk.Button(
        status_bar_frame, 
        text="AI: Lv.1",
        fg="green", 
        relief=tk.RAISED,
        padx=5)

    # 버튼 명령 설정 (aapp 객체와 자기 자신(button)을 넘겨줌)
    depth_button.config(command=lambda: toggle_depth(aapp, depth_button))

    undo_button.pack(side=tk.LEFT, padx=(2, 2), pady=2) # 되돌리기 버튼 배치 정보
    depth_button.pack(side=tk.LEFT, padx=(2, 2), pady=2) # Undo 옆에 배치
    reset_button.pack(side=tk.LEFT, padx=(5, 2), pady=2) # 왼쪽부터 버튼 배치 시작 (리셋 버튼)
    rules_button.pack(side=tk.LEFT, padx=(2, 5), pady=2) # (룰 설명 버튼)

    window.protocol("WM_DELETE_WINDOW", on_close) # X버튼 누르면 창 생성("종료하시겠습니까?")
    window.mainloop()
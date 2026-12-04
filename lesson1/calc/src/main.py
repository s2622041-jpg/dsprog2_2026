import math
import random
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)
    height: int = 52
    # 文字が折り返されないように内側の余白をなくす
    style: ft.ButtonStyle = field(
        default_factory=lambda: ft.ButtonStyle(padding=ft.Padding.all(0))
    )


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_700
    color: ft.Colors = ft.Colors.WHITE


# ★追加: 科学計算用ボタン
@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_800
    color: ft.Colors = ft.Colors.WHITE


# ★追加: 科学計算ボタンのラベル一覧(8個)
SCIENTIFIC_FUNCTIONS = (
    "sin", "cos", "tan", "√",
    "log", "ln", "x²", "π",
)


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=36)

        # 演算子の見た目(÷ × −)と、計算に使う記号(/ * -)を分けるために data を使う
        def b(cls, label, data=None, **kwargs):
            return cls(
                content=label, data=data, on_click=self.button_clicked, **kwargs
            )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                # ★追加: 科学計算ボタン 1行目
                ft.Row(
                    controls=[
                        b(ScientificButton, "sin"),
                        b(ScientificButton, "cos"),
                        b(ScientificButton, "tan"),
                        b(ScientificButton, "√"),
                    ]
                ),
                # ★追加: 科学計算ボタン 2行目
                ft.Row(
                    controls=[
                        b(ScientificButton, "log"),
                        b(ScientificButton, "ln"),
                        b(ScientificButton, "x²"),
                        b(ScientificButton, "π"),
                    ]
                ),
                ft.Row(
                    controls=[
                        b(ExtraActionButton, "AC"),
                        b(ExtraActionButton, "+/-"),
                        b(ExtraActionButton, "%"),
                        b(ActionButton, "÷", "/"),
                    ]
                ),
                ft.Row(
                    controls=[
                        b(DigitButton, "7"),
                        b(DigitButton, "8"),
                        b(DigitButton, "9"),
                        b(ActionButton, "×", "*"),
                    ]
                ),
                ft.Row(
                    controls=[
                        b(DigitButton, "4"),
                        b(DigitButton, "5"),
                        b(DigitButton, "6"),
                        b(ActionButton, "−", "-"),
                    ]
                ),
                ft.Row(
                    controls=[
                        b(DigitButton, "1"),
                        b(DigitButton, "2"),
                        b(DigitButton, "3"),
                        b(ActionButton, "+"),
                    ]
                ),
                ft.Row(
                    controls=[
                        b(DigitButton, "Rand"),
                        b(DigitButton, "0"),
                        b(DigitButton, "."),
                        b(ActionButton, "="),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        # data があればそれを、無ければボタンの文字を使う
        data = e.control.data if e.control.data is not None else e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        # Rand: 0以上1未満の乱数を表示する
        elif data == "Rand":
            self.result.value = round(random.random(), 8)
            self.new_operand = True

        # ★追加: 科学計算ボタンが押されたとき
        elif data in SCIENTIFIC_FUNCTIONS:
            self.result.value = self.scientific(data, self.result.value)
            self.new_operand = True

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data in ("="):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data in ("%"):
            self.result.value = float(self.result.value) / 100
            self.reset()

        elif data in ("+/-"):
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        self.update()

    # ★追加: 科学計算の処理(表示中の値に対して即座に計算する)
    def scientific(self, func, value):
        try:
            x = float(value)
            if func == "sin":
                ans = math.sin(math.radians(x))  # 度数法で入力
            elif func == "cos":
                ans = math.cos(math.radians(x))
            elif func == "tan":
                ans = math.tan(math.radians(x))
            elif func == "√":
                ans = math.sqrt(x)
            elif func == "log":
                ans = math.log10(x)  # 常用対数
            elif func == "ln":
                ans = math.log(x)  # 自然対数
            elif func == "x²":
                ans = x**2
            elif func == "π":
                ans = math.pi
            # sin(180)=1.2e-16 のような誤差を丸める
            return self.format_number(round(ans, 10))
        except (ValueError, OverflowError):
            # 負数の√、0以下のlogなど
            return "Error"

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
import flet as ft
import requests

# 気象庁のAPI
AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
# 天気コードに対応するアイコン画像
ICON_URL = "https://www.jma.go.jp/bosai/forecast/img/{code}.svg"

# 天気コード → 天気の文字(主なもの)
WEATHER_TEXT = {
    "100": "晴れ",
    "101": "晴れ時々くもり",
    "102": "晴れ一時雨",
    "103": "晴れ時々雨",
    "104": "晴れ一時雪",
    "105": "晴れ時々雪",
    "110": "晴れのち時々くもり",
    "111": "晴れのちくもり",
    "112": "晴れのち一時雨",
    "113": "晴れのち時々雨",
    "114": "晴れのち雨",
    "115": "晴れのち一時雪",
    "200": "くもり",
    "201": "くもり時々晴れ",
    "202": "くもり一時雨",
    "203": "くもり時々雨",
    "204": "くもり一時雪",
    "205": "くもり時々雪",
    "210": "くもりのち時々晴れ",
    "211": "くもりのち晴れ",
    "212": "くもりのち一時雨",
    "213": "くもりのち時々雨",
    "214": "くもりのち雨",
    "300": "雨",
    "301": "雨時々晴れ",
    "302": "雨時々止む",
    "303": "雨時々雪",
    "311": "雨のち晴れ",
    "313": "雨のちくもり",
    "314": "雨のち時々雪",
    "400": "雪",
    "401": "雪時々晴れ",
    "402": "雪時々止む",
    "403": "雪時々雨",
    "411": "雪のち晴れ",
    "413": "雪のちくもり",
    "414": "雪のち雨",
}


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.WHITE),
        title=ft.Text("天気予報", color=ft.Colors.WHITE),
        bgcolor=ft.Colors.INDIGO_900,
    )

    # 右側に表示する部品
    title_text = ft.Text("左の一覧から地域を選んでください", size=20)
    forecast_area = ft.ResponsiveRow()

    # 天気予報の1日分のカード
    def make_card(date, code, pop, temp_min, temp_max):
        text = WEATHER_TEXT.get(code, f"天気コード {code}")
        return ft.Container(
            col={"sm": 6, "md": 4, "xl": 3},
            bgcolor=ft.Colors.WHITE,
            border_radius=ft.BorderRadius.all(10),
            padding=15,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Text(date, size=13),
                    ft.Image(src=ICON_URL.format(code=code), width=56, height=56),
                    ft.Text(text, size=13),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Text(f"{temp_min}°C" if temp_min else "- °C", color=ft.Colors.BLUE),
                            ft.Text("/"),
                            ft.Text(f"{temp_max}°C" if temp_max else "- °C", color=ft.Colors.RED),
                        ],
                    ),
                    ft.Text(f"降水確率 {pop}%" if pop else "降水確率 -", size=12),
                ],
            ),
        )

    # 地域がクリックされたら、その地域の天気予報を取得して表示する
    def show_forecast(e):
        code = e.control.data
        title_text.value = f"{offices[code]['name']}の天気予報"
        forecast_area.controls = [ft.ProgressRing()]
        page.update()

        try:
            data_json = requests.get(FORECAST_URL.format(code=code), timeout=10).json()
        except (requests.RequestException, ValueError):
            forecast_area.controls = [ft.Text("天気情報を取得できませんでした")]
            page.update()
            return

        # data_json[1] が週間予報(7日分)
        weekly = data_json[1]["timeSeries"]
        dates = weekly[0]["timeDefines"]
        weather_codes = weekly[0]["areas"][0]["weatherCodes"]
        pops = weekly[0]["areas"][0]["pops"]
        temps_min = weekly[1]["areas"][0]["tempsMin"]
        temps_max = weekly[1]["areas"][0]["tempsMax"]

        cards = []
        for i, date in enumerate(dates):
            cards.append(
                make_card(
                    date[:10],
                    weather_codes[i],
                    pops[i],
                    temps_min[i],
                    temps_max[i],
                )
            )
        forecast_area.controls = cards
        page.update()

    # 地域リスト(area.json)を取得して、左側の一覧を作る
    sidebar_items = []
    try:
        area_json = requests.get(AREA_URL, timeout=10).json()
        centers = area_json["centers"]
        offices = area_json["offices"]

        for center_code, center in centers.items():
            sidebar_items.append(
                ft.ExpansionTile(
                    title=ft.Text(center["name"]),
                    subtitle=ft.Text(center_code),
                    controls=[
                        ft.ListTile(
                            title=ft.Text(offices[office_code]["name"]),
                            subtitle=ft.Text(office_code),
                            data=office_code,
                            on_click=show_forecast,
                        )
                        for office_code in center["children"]
                    ],
                )
            )
    except (requests.RequestException, ValueError):
        offices = {}
        sidebar_items.append(ft.Text("地域リストを取得できませんでした"))

    sidebar = ft.Container(
        width=280,
        bgcolor=ft.Colors.BLUE_GREY_100,
        content=ft.Column(controls=sidebar_items, scroll=ft.ScrollMode.AUTO),
    )

    content = ft.Container(
        expand=True,
        bgcolor=ft.Colors.BLUE_GREY_50,
        padding=20,
        content=ft.Column(
            controls=[title_text, forecast_area],
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    page.add(
        ft.Row(
            controls=[sidebar, content],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
        )
    )


if __name__ == "__main__":
    ft.run(main)
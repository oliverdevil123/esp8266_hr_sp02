
from kivy.clock import Clock
from kivy.lang import Builder
from kivymd.app import MDApp
from kivy_garden.matplotlib import FigureCanvasKivyAgg
import matplotlib.pyplot as plt
import requests
import collections

KV = """
BoxLayout:
    orientation: "vertical"
    MDTopAppBar:
        title: "Pulse Oximeter"
        md_bg_color: app.theme_cls.primary_color
        elevation: 10

    MDBoxLayout:
        orientation: "horizontal"
        size_hint_y: 0.2
        padding: "10dp"
        spacing: "20dp"

        MDLabel:
            id: hr_label
            text: "HR: -- bpm"
            halign: "center"
            font_style: "H4"

        MDLabel:
            id: spo2_label
            text: "SpO2: -- %"
            halign: "center"
            font_style: "H4"

    BoxLayout:
        id: chart_box
        orientation: "vertical"
"""

class PulseApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.root = Builder.load_string(KV)

        # setup matplotlib figure
        self.hr_data = collections.deque(maxlen=50)
        self.spo2_data = collections.deque(maxlen=50)
        self.t_data = collections.deque(maxlen=50)

        self.fig, self.ax = plt.subplots()
        self.hr_line, = self.ax.plot([], [], label="Nhịp Tim (bpm)")
        self.spo2_line, = self.ax.plot([], [], label="SpO2 (%)")
        self.ax.legend(loc="upper right")
        self.ax.set_ylim(50, 110)  
        self.ax.set_xlabel("Time (s)")

        self.canvas = FigureCanvasKivyAgg(self.fig)
        self.root.ids.chart_box.add_widget(self.canvas)

        # Schedule update every 0.5s 
        Clock.schedule_interval(self.update_data, 0.5)

        return self.root

    def update_data(self, dt):
        try:
            # đổi IP ESP8266 tại đây
            url = "http://192.168.1.223/data"
            r = requests.get(url, timeout=2)
            data = r.json()
            hr = data.get("hr", 0)
            spo2 = data.get("spo2", 0)

            # update label
            self.root.ids.hr_label.text = f"Nhịp tim: {hr:.1f} bpm"
            self.root.ids.spo2_label.text = f"SpO2: {spo2:.1f} %"

            # update chart data
            t = self.t_data[-1] + 1 if self.t_data else 0
            self.t_data.append(t)
            self.hr_data.append(hr)
            self.spo2_data.append(spo2)

            self.hr_line.set_data(self.t_data, self.hr_data)
            self.spo2_line.set_data(self.t_data, self.spo2_data)

            self.ax.set_xlim(max(0, t-50), t+1)

            # dùng draw_idle thay vì draw để mượt hơn
            self.canvas.draw_idle()

        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    PulseApp().run()

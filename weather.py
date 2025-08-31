import tkinter as tk
from tkinter import messagebox
import requests, random, time, math
import winsound  # Windows only

API_KEY = "79456ef50624e675d6f060fb659108ca"  # Replace with your OpenWeatherMap API key

root = tk.Tk()
root.title("Prerna's Weather App")
root.geometry("400x500")
root.configure(bg="#1e1e1e")

canvas = tk.Canvas(root, width=400, height=300, highlightthickness=0)
canvas.pack()

city_entry = tk.Entry(root, font=("Times New Roman", 14), justify="center", bg="#333", fg="white", insertbackground="white")
city_entry.insert(0, "Search a city")
city_entry.pack(pady=8)

temp_label = tk.Label(root, font=("Times New Roman", 14), bg="#1e1e1e", fg="white")
temp_label.pack()
wind_label = tk.Label(root, font=("Times New Roman", 12), bg="#1e1e1e", fg="white")
wind_label.pack()
humidity_label = tk.Label(root, font=("Times New Roman", 12), bg="#1e1e1e", fg="white")
humidity_label.pack()
weather_label = tk.Label(root, font=("Times New Roman", 13), bg="#1e1e1e", fg="white")
weather_label.pack(pady=5)

clouds, raindrops, sun, moon, stars, lightning, snowflakes = [], [], None, None, [], None, []
sun_grow, moon_grow = True, True

def draw_gradient(day=True):
    canvas.delete("gradient")
    if day:
        for i in range(0, 300, 2):
            r = 135 - i//10
            g = 206 - i//15
            b = 250 - i//20
            r,g,b = max(r,0), max(g,0), max(b,0)
            canvas.create_rectangle(0,i,400,i+2,outline="",fill=f"#{r:02x}{g:02x}{b:02x}", tags="gradient")
    else:
        for i in range(0,300,2):
            r,g,b = 25 + i//20, 20 + i//25, 60 + i//15
            canvas.create_rectangle(0,i,400,i+2,outline="",fill=f"#{r:02x}{g:02x}{b:02x}", tags="gradient")

def animate():
    global sun, moon, sun_grow, moon_grow
    for c in clouds:
        canvas.move(c, 1, 0)
        if canvas.coords(c)[0] > 400:
            canvas.move(c,-500,0)

    for drop in raindrops:
        canvas.move(drop,0,5)
        if canvas.coords(drop)[1] > 300:
            canvas.move(drop,0,-300)

    for flake in snowflakes:
        canvas.move(flake,0,3)
        if canvas.coords(flake)[1]>300:
            canvas.move(flake,0,-300)

    if lightning:
        if random.random()<0.02:
            canvas.configure(bg="white")
            for c in clouds:
                canvas.itemconfig(c, fill="white")
            try:
                winsound.PlaySound("thunder.wav",winsound.SND_ASYNC)
            except:
                pass
            for _ in range(3):
                canvas.move("all", random.randint(-5,5), random.randint(-5,5))
            root.after(100, lambda: [canvas.configure(bg="#1e1e1e"),
                                     [canvas.itemconfig(c, fill="grey80") for c in clouds if "grey80" in canvas.itemcget(c,"fill") or "grey70" in canvas.itemcget(c,"fill")],
                                     canvas.move("all", 0,0)])

    if sun and canvas.coords(sun):
        x1,y1,x2,y2 = canvas.coords(sun)
        if sun_grow:
            canvas.coords(sun,x1-0.5,y1-0.5,x2+0.5,y2+0.5)
            if x2-x1>100: sun_grow=False
        else:
            canvas.coords(sun,x1+0.5,y1+0.5,x2-0.5,y2-0.5)
            if x2-x1<80: sun_grow=True

    if moon and canvas.coords(moon):
        x1,y1,x2,y2 = canvas.coords(moon)
        if moon_grow:
            canvas.coords(moon,x1-0.3,y1-0.3,x2+0.3,y2+0.3)
            if x2-x1>75: moon_grow=False
        else:
            canvas.coords(moon,x1+0.3,y1+0.3,x2-0.3,y2-0.3)
            if x2-x1<60: moon_grow=True
        cx,cy=(x1+x2)/2,(y1+y2)/2
        for s in stars:
            sx1,sy1,sx2,sy2=canvas.coords(s)
            sx,sy=(sx1+sx2)/2,(sy1+sy2)/2
            angle=0.02
            dx,dy=sx-cx,sy-cy
            nx=dx*math.cos(angle)-dy*math.sin(angle)+cx
            ny=dx*math.sin(angle)+dy*math.cos(angle)+cy
            canvas.move(s,nx-sx,ny-sy)

    root.after(50,animate)

def show_default():
    canvas.delete("all")
    draw_gradient(day=True)
    canvas.create_text(200,150, text="Prerna's Weather App", fill="white", font=("Times New Roman",20,"bold"))
    temp_label.config(text="Temperature: --°C")
    wind_label.config(text="Wind: -- km/h")
    humidity_label.config(text="Humidity: --%")
    weather_label.config(text="Weather: --")
    clouds.clear()
    raindrops.clear()
    snowflakes.clear()
    stars.clear()

def show_weather():
    global clouds, raindrops, sun, moon, stars, lightning, snowflakes, sun_grow, moon_grow
    city=city_entry.get().strip()
    if not city or city=="Search a city":
        show_default()
        return

    url=f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    data=requests.get(url).json()
    if data.get("cod")!=200:
        messagebox.showerror("Error",f"City not found: {city}")
        return

    weather=data["weather"][0]["main"].lower()
    temp=data["main"]["temp"]
    wind_speed = data["wind"]["speed"]
    humidity = data["main"]["humidity"]
    temp_label.config(text=f"Temperature: {temp}°C")
    wind_label.config(text=f"Wind: {wind_speed} km/h")
    humidity_label.config(text=f"Humidity: {humidity}%")
    weather_label.config(text=f"Weather: {weather.title()}")

    now=time.time()
    sunrise=data["sys"]["sunrise"]
    sunset=data["sys"]["sunset"]
    day_theme = sunrise<now<sunset

    canvas.delete("all")
    draw_gradient(day_theme)
    clouds, raindrops, sun, moon, stars, lightning, snowflakes=[],[],None,None,[],None,[]
    sun_grow, moon_grow=True,True

    if "cloud" in weather:
        for i in range(2):
            clouds.append(canvas.create_oval(-80+i*180,60,80+i*180,120,fill="grey80",outline=""))
    elif "rain" in weather:
        for i in range(80):
            x,y=random.randint(0,400),random.randint(-300,0)
            raindrops.append(canvas.create_line(x,y,x,y+10,fill="skyblue"))
    elif "thunder" in weather:
        for i in range(2):
            clouds.append(canvas.create_oval(-80+i*200,70,100+i*200,130,fill="grey70",outline=""))
        lightning=canvas.create_polygon(200,50,220,120,190,120,210,200,fill="yellow",outline="",state="hidden")
    elif "snow" in weather:
        for i in range(80):
            x,y=random.randint(0,400),random.randint(-300,0)
            snowflakes.append(canvas.create_oval(x,y,x+4,y+4,fill="white",outline=""))
    elif "clear" in weather:
        if day_theme:
            sun=canvas.create_oval(160,80,240,160,fill="gold",outline="")
        else:
            moon=canvas.create_oval(160,80,230,150,fill="white",outline="")
            for _ in range(20):
                x,y=random.randint(0,400),random.randint(0,150)
                stars.append(canvas.create_oval(x,y,x+2,y+2,fill="white",outline=""))

btn=tk.Button(root,text="Get Weather",command=show_weather,font=("Times New Roman",13),bg="#444",fg="white")
btn.pack(pady=8)

show_default()
animate()
root.mainloop()






























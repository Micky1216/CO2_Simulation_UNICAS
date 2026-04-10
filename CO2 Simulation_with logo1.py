import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

# ---------------------------------------------------------
# CO2 SIMULATION FUNCTION
# ---------------------------------------------------------
def simulate_co2(AER, area, persons, co2_back, co2_out, ER_per_person_Ls, minutes=270):
    height = 1.0
    volume = area * height

    ER_ppm_m3_h = (
        ER_per_person_Ls * 3600.0 / 1000.0 * persons *
        1.8336525 * 22.4 / 44.01 * 1_000_000.0
    )

    ER_ppm_h = ER_ppm_m3_h / volume
    dt = 1.0 / 60.0

    co2 = np.zeros(minutes)
    co2[0] = co2_back

    for t in range(1, minutes):
        C = co2[t - 1]
        dCdt = ER_ppm_h - AER * (C - co2_out)
        co2[t] = C + dCdt * dt

    return co2


def find_AER(area, persons, co2_back, Indoor_co2_median, ER_per_person_Ls):
    co2_out = co2_back
    low, high = 0.01, 20.0

    for _ in range(80):
        mid = 0.5 * (low + high)
        co2_curve = simulate_co2(mid, area, persons, co2_back, co2_out, ER_per_person_Ls)
        final = co2_curve[-1]

        if abs(final - Indoor_co2_median) < 0.1:
            return mid, co2_curve

        if final > Indoor_co2_median:
            low = mid
        else:
            high = mid

    return mid, co2_curve


# ---------------------------------------------------------
# GUI FUNCTION
# ---------------------------------------------------------
def run_simulation():
    try:
        area = float(area_entry.get())
        persons = float(persons_entry.get())
        co2_back = float(co2_back_entry.get())
        indoor_target = float(indoor_entry.get())
        er = float(er_entry.get())

        AER, co2_curve = find_AER(area, persons, co2_back, indoor_target, er)

        result_label.config(text=f"Required AER: {AER:.3f} 1/h")

        time = np.arange(0, 270)

        plt.figure(figsize=(8, 4))
        plt.plot(time, co2_curve, label="CO₂ (ppm)")
        plt.axhline(indoor_target, linestyle='--', label="Target")
        plt.xlabel("Time (min)")
        plt.ylabel("CO₂ (ppm)")
        plt.title("CO₂ Concentration Over Time")
        plt.legend()
        plt.grid()
        plt.show()

    except ValueError:
        result_label.config(text="⚠️ Please enter valid numbers")


# ---------------------------------------------------------
# MAIN WINDOW
# ---------------------------------------------------------
root = tk.Tk()
root.title("CO₂ Simulation Tool")
root.geometry("700x750")
root.configure(bg="white")

# ---------------------------------------------------------
# HEADER (LOGO + TITLE)
# ---------------------------------------------------------
header = tk.Frame(root, bg="white")
header.pack(pady=20)

# Load logo
img = Image.open("logo.png")  # <-- your university logo
img.thumbnail((300, 300))
logo = ImageTk.PhotoImage(img)

logo_label = tk.Label(header, image=logo, bg="white")
logo_label.pack()

title_label = tk.Label(
    header,
    text="CO₂ Simulation Tool",
    font=("Helvetica", 20, "bold"),
    bg="white"
)
title_label.pack(pady=10)

# ---------------------------------------------------------
# INPUT SECTION
# ---------------------------------------------------------
input_frame = tk.Frame(root, bg="white")
input_frame.pack(pady=10)

def create_input(parent, label):
    frame = tk.Frame(parent, bg="white")
    frame.pack(pady=8)

    tk.Label(frame, text=label, font=("Helvetica", 11), bg="white").pack()
    entry = tk.Entry(frame, width=30)
    entry.pack()

    return entry

area_entry = create_input(input_frame, "Floor Area (m²)")
persons_entry = create_input(input_frame, "Number of Persons")
co2_back_entry = create_input(input_frame, "Outdoor CO₂ (ppm)")
indoor_entry = create_input(input_frame, "Indoor Target CO₂ (ppm)")
er_entry = create_input(input_frame, "Emission Rate (L/s/person)")

# ---------------------------------------------------------
# BUTTON
# ---------------------------------------------------------
ttk.Button(root, text="Run Simulation", command=run_simulation).pack(pady=25)

# ---------------------------------------------------------
# RESULT
# ---------------------------------------------------------
result_label = tk.Label(root, text="", font=("Helvetica", 12), bg="white")
result_label.pack(pady=10)

# ---------------------------------------------------------
# RUN APP
# ---------------------------------------------------------
root.mainloop()

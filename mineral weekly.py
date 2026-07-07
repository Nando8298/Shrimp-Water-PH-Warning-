import pandas as pd
import datetime as dt
from datetime import timedelta
import csv

data = pd.read_csv("Book1.csv")
date = dt.datetime.today().date()

def main1():
    i = 0
    while i < len(data):     
        pond = data.iloc[i]["Pond"]
        alkaline = data.iloc[i]["Alk"]
        phPagi = data.iloc[i]["PH_9"]
        a = alk(alkaline, phPagi)
        nh = data.iloc[i]["NH3"]
        b = nh3(nh)
        no = data.iloc[i]["NO2"]
        c = n02(no)
        text = f'Pond, {pond} \n'
        if alk == "normal" or nh3 == "normal" or n02 == "normal":
            text = f'Pond, {pond}'
        if alk != "normal":
            text += f'Alk, {a}'
        if nh3 != "normal":
            text += f'nh3, {b}'
        if n02 != "normal":
            text += f'n02, {c}'
        i += 1
        print(text)
        text = ""
        hist = [date,pond,a,phPagi,b,c]
        with open('historyweekly.csv', 'a', newline = '') as file:
            writer = csv.writer(file)
            writer.writerow(hist)

def alk(a,b):
    if a < 120 and b <7.5:
        resultalk = [f"Alk rendah:{a}, plankton tidak bisa berbentuk"]
    elif a >= 200 and b > 8:
        resultalk = [f"Alk tinggi:{a}, udang tidak mau makan, ADG rendah"]
    else:
        resultalk = ["normal"]
    return(resultalk)

def nh3(b):
    if b >= 1:
        resultnh3 = [f"NH3 = {b}, Rekomendasi : Ganti air atau pakai probiotik + molase"]
    else:
        resultnh3 = ["normal"]    
    return(resultnh3)

def n02(c):
    if c > 0.1 :
        resultn02 = [f"{c} N02 diatas standar"]
    else:
        resultn02 = ["normal"]
    return(resultn02)

if __name__ == "__main__":
    history = pd.read_csv("historyweekly.csv")
    history["date"] = pd.to_datetime(history["date"])
    x = len(history)
    start = history.iloc[x-1]["date"]
    end = pd.to_datetime(date)
    difference = end - start
    comeback = start + timedelta(days=7)

    if difference.days < 7:
        print(f"come back on {comeback}")
    else:
        main1()
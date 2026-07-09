import pandas as pd
import datetime as dt
from datetime import timedelta
import csv
import os
from decimal import Decimal, ROUND_CEILING


excel = "shrimp_farm_data.xlsx"

dic = [
    {"pH": "low", "text": "Rekomendasi : Kapur aktif \n  Qty : 5.21 ppm/10kg \n  Jam : Malam, 19:00-24:00\n"},
    {"pH": "high", "text": "Rekomendasi : Molase \n  Qty : 5.21ppm/10kg \n  Jam : Malam, 19:00-24:00 \n"}
]

date = dt.datetime.today().date()

def morning(a):
    if a < 7.5:
        resultpagi = [f'pH rendah {a} <7.5 \n {dic[0]["text"]}', 0]
    elif a > 8:
        resultpagi = [f'pH tinggi {a} >8 \n {dic[1]["text"]}', 1]
    else:
        resultpagi = ["", 0]
    return(resultpagi)

def siang(a):
    if a > 0.4:
        resultrange = ['Range tinggi (>0.4) \n Pakai : \n   1. Probiotic\n   2. Molase atau Kapur aktif\n Qty : 5.21 ppm/10kg', 1]
    else:
        resultrange = ['', 0]
    return(resultrange)

def run_daily_main():
    if not os.path.exists(excel):
        print(f"Error: {excel} tidak ditemukan.")
        return
        
    daily = pd.read_excel(excel, sheet_name="Daily_pH")
    
    i = 0
    text = ""
    while i < len(daily):
        phPagi = daily.iloc[i]["pH_06_00_00"]
        resultpagi = morning(phPagi)
        
        phrange = Decimal(str(daily.iloc[i]["14_00_00"])) - Decimal(str(phPagi))
        rounded = phrange.quantize(Decimal('0.01'), rounding=ROUND_CEILING)
        resultrange = siang(rounded)
        
        pond = daily.iloc[i]["Pond"]
        text = f'Pond, {pond} \n'
        if resultpagi[0] == '' or resultrange[0] == '':
            text = f'Pond, {pond}'
        if resultpagi[0] != '':
            text += f'Pagi, {resultpagi}'
        if resultrange[0] != '':
            text += f'Range, {resultrange} \n\n'
            
        print(text)
        text = ""
        
        hist = [date, pond, phPagi, rounded, resultpagi, resultrange, 0]
        with open('history.csv', 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(hist)
        i += 1

def alk(a, b):
    if a < 120 and b < 7.5:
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
    if c > 0.1:
        resultn02 = [f"{c} NO2 diatas standar"]
    else:
        resultn02 = ["normal"]
    return(resultn02)

def run_weekly_main():
    data_weekly = pd.read_excel(excel, sheet_name="Weekly_Minerals")

    i = 0
    text = ""
    while i < len(data_weekly):     
        pond = data_weekly.iloc[i]["Pond"]
        alkaline = data_weekly.iloc[i]["Alk"]
        phPagi = data_weekly.iloc[i]["PH_9"]
        a = alk(alkaline, phPagi)
        nh_val = data_weekly.iloc[i]["NH3"]
        b = nh3(nh_val)
        no = data_weekly.iloc[i]["NO2"]
        c = n02(no)
        
        text = f'Pond, {pond} \n'
        if a == ["normal"] or b == ["normal"] or c == ["normal"]:
            text = f'Pond, {pond}'
        if a != ["normal"]:
            text += f'Alk, {a}'
        if b != ["normal"]:
            text += f'nh3, {b}'
        if c != ["normal"]:
            text += f'n02, {c}'
            
        print(text)
        text = ""
        
        hist = [date, pond, a, phPagi, b, c]
        with open('historyweekly.csv', 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(hist)
        i += 1

def check_weekly_cooldown():
    if not os.path.exists('historyweekly.csv'):
        with open('historyweekly.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["date", "pond", "alk", "ph", "nh3", "no2"])
            
    try:
        history = pd.read_csv('historyweekly.csv')
        if len(history) == 0:
            run_weekly_main()
            return
            
        history["date"] = pd.to_datetime(history["date"])
        last_entry_date = history.iloc[-1]["date"].date()
        
        difference = date - last_entry_date
        comeback = last_entry_date + timedelta(days=7)

        if difference.days < 7:
            print(f"[Weekly Skip] Silakan kembali pada {comeback} untuk analisa mingguan selanjutnya.")
        else:
            run_weekly_main()
    except Exception:
        run_weekly_main()

if __name__ == "__main__":
    run_daily_main()
    
    check_weekly_cooldown()
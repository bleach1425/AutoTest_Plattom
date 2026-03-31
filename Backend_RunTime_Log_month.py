import os
import pandas as pd
from datetime import datetime, timedelta

# 定義資料夾路徑
data_folder = r'C:\Users\arno\BackendLog'

# 獲取所有日期資料夾（排除 monthData）
date_folders = sorted([
    d for d in os.listdir(data_folder)
    if os.path.isdir(os.path.join(data_folder, d)) and d != "monthData"
])

# 初始化工作表資料結構
sheet_data = {'cu': [], 'dk': [], 'eg': [], 'eh': []}

# 讀取每個日期資料夾內的 Excel 檔案
for folder in date_folders:
    folder_path = os.path.join(data_folder, folder)
    for file in os.listdir(folder_path):
        if file.endswith('.xlsx'):
            file_path = os.path.join(folder_path, file)
            try:
                excel_data = pd.read_excel(file_path, sheet_name=None)
                for sheet_name, df in excel_data.items():
                    if sheet_name in sheet_data:
                        df['Date'] = pd.to_datetime(folder)
                        sheet_data[sheet_name].append(df)
            except Exception as e:
                print(f"讀取失敗: {file_path}, 錯誤: {e}")

# 計算上個月的起訖日
today = datetime.now()
first_day_of_current_month = today.replace(day=1)
last_day_of_last_month = first_day_of_current_month - timedelta(days=1)
first_day_of_last_month = last_day_of_last_month.replace(day=1)

# 統計輸出結果
output_data = {}

# 分別處理各站的分頁
for sheet_name, dfs in sheet_data.items():
    if not dfs:
        print(f"警告: 工作表 '{sheet_name}' 沒有數據")
        continue

    full_df = pd.concat(dfs, ignore_index=True)

    if '單元' not in full_df.columns or '耗時' not in full_df.columns:
        print(f"警告: 工作表 '{sheet_name}' 的欄位缺失")
        continue

    full_df['Date'] = pd.to_datetime(full_df['Date'])

    # 過濾上個月資料
    filtered_df = full_df[
        (full_df['Date'] >= first_day_of_last_month) &
        (full_df['Date'] <= last_day_of_last_month)
    ]

    if filtered_df.empty:
        print(f"警告: 工作表 '{sheet_name}' 在上個月無資料")
        continue

    # 計算有效天數
    valid_days_count = len(filtered_df['Date'].dt.date.unique())

    # 改為總耗時 / 有效天數
    sum_df = filtered_df.groupby('單元')['耗時'].sum().reset_index()
    sum_df['近一個月的平均耗時'] = (sum_df['耗時'] / valid_days_count).round(2)
    sum_df.drop(columns='耗時', inplace=True)

    output_data[sheet_name] = sum_df

# 判斷輸出月份
if today.month == 1:
    N_year = today.year - 1
    N_month = 12
else:
    N_year = today.year
    N_month = today.month - 1

# 建立輸出目錄
outputdir = os.path.join(data_folder, 'monthData')
os.makedirs(outputdir, exist_ok=True)

# 輸出檔案路徑
output_file = os.path.join(outputdir, f'{N_year}_{N_month}月統計結果.xlsx')

# 寫入 Excel
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    for sheet_name, df in output_data.items():
        df.to_excel(writer, sheet_name=sheet_name, index=False)

print(f'統計結果已儲存至 {output_file}')
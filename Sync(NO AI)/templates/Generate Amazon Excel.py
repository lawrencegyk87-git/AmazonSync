import pandas as pd

# Define the Master Headers in your specific order
data = {
    "SKU": ["YOUR-MERCHANT-SKU"],
    "EAN": ["1234567890123"],
    "Title": ["Premium Widget Name"],
    "Description": ["<p><b>Bold</b> product description.</p>"],
    
    # --- BULLETS (1-7) ---
    "Bullet_1": ["Key Feature 1"],
    "Bullet_2": ["Key Feature 2"],
    "Bullet_3": ["Key Feature 3"],
    "Bullet_4": ["Key Feature 4"],
    "Bullet_5": ["Key Feature 5"],
    "Bullet_6": ["Key Feature 6"],
    "Bullet_7": ["Key Feature 7"],
    
    "Search_Terms": ["keyword1 keyword2 keyword3"],
    
    # --- IMAGES ---
    "Main_Image": ["https://links.imagerelay.com/cdn/.../main.jpg"],
    "Image_1": ["https://links.imagerelay.com/cdn/.../side.jpg"],
    "Image_2": [""],
    "Image_3": [""],
    "Image_4": [""],
    "Image_5": [""],
    "Image_6": [""],
    
    # --- PRICE (Kept at end or you can move it) ---
    "Price": [29.99],
    "Currency": ["USD"],
}

df = pd.DataFrame(data)

file_name = "amazon_sync_template_v5.xlsx"
writer = pd.ExcelWriter(file_name, engine='xlsxwriter')
df.to_excel(writer, sheet_name='Sync_Data', index=False)

# Formatting
workbook  = writer.book
worksheet = writer.sheets['Sync_Data']
header_format = workbook.add_format({'bold': True, 'text_wrap': True, 'valign': 'top', 'fg_color': '#D7E4BC', 'border': 1})

# Column Widths
worksheet.set_column(0, 1, 20)  # SKU/EAN
worksheet.set_column(2, 3, 40)  # Title/Desc
worksheet.set_column(4, 10, 25) # Bullets
worksheet.set_column(11, 20, 15) # Images & Price

for col_num, value in enumerate(df.columns.values):
    worksheet.write(0, col_num, value, header_format)

writer.close()
print(f"✅ Template generated: {file_name}")
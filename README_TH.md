# AI Web Bridge — MVP

โปรเจกต์เริ่มต้นแบบเรียบง่าย ใช้:
- Python 3.12+
- Streamlit เป็น Dashboard
- Playwright เชื่อม Chrome ผ่าน CDP
- Gemini ผ่านหน้าเว็บไซต์ที่เปิดอยู่ใน Chrome (ไม่ใช้ API)
- SQLite เก็บประวัติ Task แบบพื้นฐาน

## ข้อจำกัดของ MVP
1. ต้องเปิด Chrome ด้วย Remote Debugging และโปรไฟล์แยกของโปรเจกต์
2. ผู้ใช้ต้องเปิด Web 1 และ Gemini และ Login ด้วยตนเอง
3. ยังไม่มี URL/DOM ของ Web 1 จึงต้องปรับ CSS Selector ให้ตรงเว็บไซต์จริง
4. Gemini เปลี่ยนหน้าเว็บหรือ Selector ได้ ระบบจึงมีช่องให้ปรับ Selector
5. เวอร์ชันนี้ใช้ปุ่มกดทีละขั้น: อ่านข้อมูล → ส่งให้ Gemini → ตรวจคำตอบ
6. ไม่มีการกดส่งคำตอบกลับ Web 1 อัตโนมัติ ใช้สำหรับแบบฝึกหัด/Workflow ที่อนุญาตให้ใช้ AI และให้ผู้ใช้ตรวจคำตอบเองเท่านั้น

## ติดตั้งบน Windows

เปิด PowerShell ในโฟลเดอร์โปรเจกต์:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium
```

ถ้ามี Python 3.12 อยู่แล้ว ไม่ต้องติดตั้งซ้ำ

## เปิด Chrome สำหรับโปรเจกต์

ปิด Chrome โปรไฟล์ที่ใช้ประจำก่อน จากนั้นเปิด PowerShell แล้วใช้คำสั่ง (ปรับ path chrome.exe หากจำเป็น):

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" `
  --remote-debugging-port=9222 `
  --user-data-dir="$env:USERPROFILE\ai-bridge-chrome"
```

หาก Chrome อยู่ใน x86 path ให้ลอง:

```powershell
& "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe" `
  --remote-debugging-port=9222 `
  --user-data-dir="$env:USERPROFILE\ai-bridge-chrome"
```

เปิด Web 1 และ Gemini ใน Chrome หน้าต่างนี้ แล้ว Login ด้วยตนเอง
อย่าใช้โปรไฟล์ Chrome หลักหรือแชร์พอร์ต Debugging ออกอินเทอร์เน็ต

## รัน Dashboard

เปิด Terminal อีกหน้าต่างในโฟลเดอร์โปรเจกต์:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

## วิธีทดลองกับเว็บจำลอง

เปิด Terminal อีกหน้าต่าง:

```powershell
cd mock_site
python -m http.server 8000
```

จากนั้นเปิด `http://127.0.0.1:8000` ใน Chrome โปรไฟล์ AI Web Bridge

ใน Dashboard:
1. กด Refresh Chrome Tabs
2. เลือก Tab ของเว็บจำลองเป็น Web 1
3. เลือก Tab Gemini เป็น AI Tab
4. ใช้ Selector เริ่มต้น `.category`, `.exercise`, `.question`
5. กด Read Web 1
6. เลือกข้อมูลที่ต้องการ แล้วกด Send to Gemini
7. ตรวจคำตอบใน Dashboard

## Selector ของ Gemini

ค่าเริ่มต้นเป็นเพียงตัวอย่างและอาจต้องปรับตามหน้า Gemini ณ วันที่ใช้งาน:
- Input: `rich-textarea [contenteditable="true"]`
- Send button: `button[aria-label*="Send"]`
- Response: `model-response`

ถ้ากดส่งไม่ได้หรืออ่านคำตอบไม่ได้ ให้ตรวจ DOM ของหน้า Gemini และปรับ Selector ใน Sidebar
อย่าพยายามหลบเลี่ยง CAPTCHA, ระบบป้องกัน หรือข้อจำกัดของเว็บไซต์

## ไฟล์หลัก
- `app.py`: Dashboard
- `browser_service.py`: เชื่อม Chrome และอ่านหน้าเว็บ
- `gemini_adapter.py`: ส่งข้อความและอ่านคำตอบจากหน้า Gemini
- `storage.py`: SQLite task history
- `mock_site/`: เว็บตัวอย่างสำหรับทดสอบ

## Troubleshooting
- `Connection refused`: ตรวจว่า Chrome เปิดด้วย `--remote-debugging-port=9222`
- ไม่พบ Tab: เปิดเว็บไซต์ใน Chrome โปรไฟล์แยก แล้วกด Refresh Chrome Tabs
- ไม่พบหมวดหมู่/แบบฝึกหัด/คำถาม: ปรับ CSS Selector ให้ตรงกับ Web 1
- Gemini ไม่รับข้อความหรืออ่านคำตอบไม่ได้: Selector ของ Gemini อาจเปลี่ยน ต้องตรวจและปรับเอง

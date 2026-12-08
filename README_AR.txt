#edit
#EDIT

Personal AI OS — Local Agent (نسخة تجريبية على Windows 11)
=======================================================

الهدف:
تجربة أول قدرة للتحكم في الكمبيوتر محلياً، قبل ربطه بالموقع.
هذه النسخة لا تتصل بسيرفر، ولا تنفذ أي أوامر عن بُعد، ولا تطلب كلمات مرور.

المتطلبات:
- Windows 11
- Python مثبت ومتاح من PowerShell.
- إنترنت عند تثبيت المكتبة المطلوبة فقط.

التثبيت:
1. فك ضغط الملف ZIP في مجلد على جهازك.
2. افتح مجلد personal-ai-os-local-agent في File Explorer.
3. اضغط في شريط العنوان بالأعلى واكتب powershell ثم Enter.
4. تأكد أن Python يعمل:
   python --version
5. أنشئ بيئة افتراضية:
   python -m venv .venv
6. ثبّت المكتبة المطلوبة:
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
7. شغّل البرنامج:
   .\.venv\Scripts\python.exe local_agent.py


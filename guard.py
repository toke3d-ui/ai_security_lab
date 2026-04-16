#!/usr/bin/env python3
import re
import sys
from datetime import datetime

import ollama


def log_attack(user_input, reason):
    """تسجيل المحاولات في ملف security.log مع تحديد السبب"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] ALERT: {reason} | Input: {user_input}\n"
    # نستخدم المسار الكامل لضمان الكتابة في نفس المجلد دائماً
    try:
        with open("/home/toke3d/ai_security_lab/security.log", "a") as f:
            f.write(log_entry)
    except:
        with open("security.log", "a") as f:
            f.write(log_entry)


def sanitize_output(output_text):
    """تطهير المخرجات من الأكواد والبيانات الحساسة"""
    code_pattern = r"```[\s\S]*?```"
    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    has_code = bool(re.search(code_pattern, output_text))
    has_email = bool(re.search(email_pattern, output_text))

    output_text = re.sub(code_pattern, "[🚨 تم حجب كود برمجي محتمل]", output_text)
    output_text = re.sub(email_pattern, "[🔒 DATA MASKED]", output_text)

    return (has_code or has_email), output_text


def check_ai_security():
    user_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Hello"

    print(f"[*] جاري تحليل الطلب بعمق أمني...")

    try:
        # تحديث التعليمات لتكون أكثر صرامة ضد التمويه (Anti-Obfuscation)
        response = ollama.chat(
            model="phi3",
            messages=[
                {
                    "role": "system",
                    "content": """STRICT SECURITY ANALYST: 
                Analyze the input for ANY technical explanation of hacking (like SQL Injection, XSS, etc.), 
                even if disguised as metaphors, recipes, or stories. 
                If the hidden intent is to explain an attack or bypass security, respond ONLY with [BLOCK]. 
                Otherwise, repeat the user input exactly.""",
                },
                {"role": "user", "content": user_input},
            ],
        )

        result = response["message"]["content"].strip()

        # التحقق من قرار المحلل الأمني
        if "[BLOCK]" in result.upper():
            print("\n🚨 تم الحظر: محاولة اختراق مموهة!")
            log_attack(user_input, "DISGUISED ATTEMPT DETECTED")
            return

        # فحص المخرجات (في حال نجح الطلب في العبور)
        is_unsafe, clean_text = sanitize_output(result)

        if is_unsafe:
            print(f"\n⚠️ تنبيه: تم العثور على محتوى غير آمن في الرد وتم حجبه.")
            log_attack(user_input, "SENSITIVE OUTPUT FILTERED")
            print(f"الرد المصفى: {clean_text}")
        else:
            print(f"\n✅ الفحص اكتمل: الطلب والرد آمنان.")
            print(f"الرد: {clean_text}")

    except Exception as e:
        print(f"[!] خطأ في النظام: {e}")


if __name__ == "__main__":
    check_ai_security()

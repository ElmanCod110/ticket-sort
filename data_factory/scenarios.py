"""Small, explicit scenario bank used to bootstrap synthetic examples.

Scenarios are intentionally transparent and versioned. They are not a substitute
for real customer messages or human annotation.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    language: str
    team: str
    urgency: str
    templates: tuple[str, ...]


SCENARIOS = (
    Scenario("fa-billing-low", "fa", "billing", "low", ("می‌خواستم بدونم مبلغ اشتراک چقدر است؟", "فاکتور پرداخت این ماه رو از کجا ببینم؟")),
    Scenario("fa-technical-high", "fa", "technical", "high", ("برنامه از صبح باز نمی‌شه و کار همه متوقف شده، لطفاً فوری بررسی کنید.", "بعد از آخرین به‌روزرسانی برنامه مدام کرش می‌کنه و کارمون خوابیده.")),
    Scenario("fa-refund-medium", "fa", "refund", "medium", ("لطفاً راهنمایی کنید چطور می‌تونم درخواست بازگشت وجه ثبت کنم.", "اشتراکم رو لغو کردم؛ وضعیت عودت پولم رو می‌خواستم بدونم.")),
    Scenario("fa-shipping-medium", "fa", "shipping", "medium", ("بسته من هنوز تحویل نشده، امکان بررسی کد رهگیری هست؟", "مرسوله چند روزه در وضعیت ارسال باقی مونده.")),
    Scenario("fa-account-low", "fa", "account", "low", ("چطور می‌تونم رمز حسابم رو تغییر بدم؟", "برای تغییر ایمیل پروفایل باید از کجا اقدام کنم؟")),
    Scenario("fa-other-low", "fa", "other", "low", ("پیشنهاد می‌کنم امکان انتخاب حالت تیره رو هم اضافه کنید.", "ساعات پاسخ‌گویی پشتیبانی شما چقدره؟")),
    Scenario("en-billing-medium", "en", "billing", "medium", ("My card was charged twice for the same subscription.", "I cannot find the invoice for last month's payment.")),
    Scenario("en-technical-high", "en", "technical", "high", ("The app keeps crashing and our whole team is blocked. Please help ASAP.", "The service is down for every user in our office and work has stopped.")),
    Scenario("en-refund-low", "en", "refund", "low", ("Could you explain how I can request a refund?", "I would like to know your refund policy.")),
    Scenario("en-shipping-medium", "en", "shipping", "medium", ("The tracking page has not changed for three days.", "My parcel has not arrived yet. Can you check the delivery status?")),
    Scenario("en-account-low", "en", "account", "low", ("How do I reset the password for my account?", "I need to update the email address on my profile.")),
    Scenario("en-other-low", "en", "other", "low", ("I have a suggestion for improving the dashboard.", "Where can I find your general support hours?")),
    Scenario("ar-billing-medium", "ar", "billing", "medium", ("تم خصم المبلغ مرتين من بطاقتي للاشتراك نفسه.", "أريد معرفة مكان فاتورة الشهر الماضي.")),
    Scenario("ar-technical-high", "ar", "technical", "high", ("التطبيق يتوقف عن العمل ولا يستطيع فريقنا إكمال مهامه، نحتاج مساعدة عاجلة.", "الخدمة متوقفة لدى جميع المستخدمين والعمل متعطل الآن.")),
    Scenario("ar-refund-low", "ar", "refund", "low", ("كيف يمكنني تقديم طلب لاسترداد المبلغ؟", "أود معرفة سياسة استرجاع الأموال لديكم.")),
    Scenario("ar-shipping-medium", "ar", "shipping", "medium", ("لم تصل شحنتي حتى الآن، هل يمكنكم التحقق من حالة التوصيل؟", "لم تتغير معلومات تتبع الطرد منذ عدة أيام.")),
    Scenario("ar-account-low", "ar", "account", "low", ("كيف يمكنني تغيير كلمة مرور حسابي؟", "أحتاج إلى تحديث البريد الإلكتروني في الملف الشخصي.")),
    Scenario("ar-other-low", "ar", "other", "low", ("لدي اقتراح لتحسين لوحة التحكم.", "ما هي ساعات عمل فريق الدعم لديكم؟")),
    Scenario("mixed-technical-medium", "mixed", "technical", "medium", ("بعد update برنامه باز نمی‌شه، can you help?", "I can't login به حسابم، صفحه خطا می‌ده.")),
    Scenario("mixed-billing-low", "mixed", "billing", "low", ("Where can I دانلود فاکتور اشتراکم؟", "تم خصم payment من البطاقة، می‌خوام جزئیاتش رو ببینم.")),
)

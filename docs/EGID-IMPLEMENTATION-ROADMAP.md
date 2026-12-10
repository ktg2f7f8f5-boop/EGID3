# EGID Engineering Implementation Roadmap
## خطة التنفيذ الهندسية التفصيلية

- **الحالة:** خطة تنفيذ مرجعية مشتقة من المصدر الحالي والوثيقة المعمارية.
- **المستودع:** `ktg2f7f8f5-boop/EGID3`
- **الفرع المستهدف:** `codex/egid3-phase3-foundation`
- **خط الأساس الذي تمت مراجعته:** `d203e18d94a84a4d8e371beaa2b4b1b8d51190da`
- **تاريخ المراجعة:** 10 ديسمبر 2026.
- **قاعدة التوثيق:** تميّز الخطة بين الموجود فعلياً في شجرة المصدر، والعمل المطلوب، وما لا يمكن إثباته قبل بيئة Frappe/ERPNext قابلة للتشغيل.

---

## 1. الهدف وطريقة الاستخدام

تحوّل هذه الخطة وثيقة EGID Master Architecture إلى وحدات عمل هندسية قابلة للتنفيذ والاختبار. وهي لا تعتبر وجود ملف Python أو DocType أو اختبار مصدر دليلاً على اكتمال التشغيل؛ الاعتماد التشغيلي يتطلب تثبيت التطبيق وترحيل قاعدة البيانات وتشغيل الاختبارات على موقع Frappe حقيقي غير إنتاجي.

**نطاق التنفيذ الأول:** العقارات الصناعية، ملفات المستثمرين، طلبات الوساطة والخدمات، رحلة المستثمر، المواعيد، لوحة الموظفين، سجل التدقيق، وإحالة المعاملات المالية للمراجعة. تظل الوحدات الأوسع في حالة مخططة إلى أن تعتمد متطلباتها.

### قواعد التنفيذ غير القابلة للتجاوز

1. الحفاظ على واجهة المستثمر EGID V4؛ أي تغيير بصري أو سلوكي واسع يحتاج قراراً مستقلاً.
2. Modular Monolith داخل تطبيق `egid`، مع فصل المجالات وواجهات واضحة.
3. فرض الهوية والصلاحيات وحالات الوحدات وانتقالات العمل على الخادم، لا على الواجهة.
4. لا يقبل الخادم هوية المستثمر أو مالك الأصل من مدخلات المتصفح؛ يستنتجها من جلسة المستخدم والربط المعتمد.
5. بيانات اصطناعية فقط في بيئات الاختبار.
6. لا تنشأ قيود أو مستندات مالية في ERPNext تلقائياً من عمليات الإدخال أو الإحالة في EGID.
7. لا تفعيل لرفع الملفات أو الإرسال الرسمي الآلي أو الإجراءات القانونية/المالية الحساسة قبل اعتماد ضوابطها ومراجعتها البشرية.
8. لا نشر إنتاجي قبل إغلاق بوابات الأمن والنسخ الاحتياطي والاستعادة وUAT.

---

## 2. قراءة الحالة الحالية

### 2.1 الموجود في المصدر عند خط الأساس

| المجال | الملفات الحالية | ما يثبته المصدر |
|---|---|---|
| الواجهة والربط | `index.html`, `frontend/egid-api-adapter.js`, `frontend/egid-v4-frappe-bridge.js`, `styles.css` | واجهة V4 وطبقة adapter/bridge؛ وضع backend اختياري وله مسار تجريبي |
| الأصول العامة | `egid/api/assets.py` | قراءة الأصول المنشورة فقط وبقائمة حقول عامة محددة |
| أصول المالك | `egid/api/owner_assets.py` | قراءة/إنشاء أصول المستثمر المرتبط بالجلسة؛ الإنشاء يبدأ Draft |
| دورة الأصل | `egid/industrial_marketplace/doctype/industrial_asset/industrial_asset.py` وملفات DocType المجاورة | قواعد انتقال حالة الأصل في طبقة المجال |
| ملف المستثمر | `egid/investor_management/doctype/investor_profile/` | تعريف Investor Profile وربط المستخدم بحقل user في المخطط |
| الوساطة | `egid/brokerage/doctype/brokerage_request/`, `egid/api/portal.py` | DocType وطلب وساطة مرتبط بالمستثمر الحالي |
| الخدمات المهنية | `egid/professional_services/doctype/professional_service_request/`, `egid/api/portal.py` | DocType وإنشاء طلب خدمة بفئات محددة |
| رحلة المستثمر | `egid/investor_journey/doctype/investor_journey/`, `egid/api/journey.py` | DocType ومراحل متسلسلة وانتقال موظفين مرحلة واحدة في كل مرة |
| المواعيد | `egid/api/appointments.py` | API لطلب/قراءة المواعيد والتحقق من ملكية الرحلة؛ **لم يظهر DocType للمواعيد في شجرة الملفات عند خط الأساس** |
| لوحة الموظفين | `egid/api/staff_dashboard.py` | ملخصات مجمعة للموظفين وقراءة تدقيق مقيدة بالمدير |
| التدقيق والإحالة المالية | `egid/audit.py`, `egid/api/finance_handoff.py`, وDocTypes تحت `egid/investor_management/doctype/` | تسجيل أحداث وإحالة مراجعة مالية دون إنشاء مستند ERPNext |
| الصلاحيات | `egid/permissions.py`, `egid/hooks.py` | hooks لصلاحيات السجل وشروط الاستعلام لعدد من DocTypes |
| اختبارات المصدر | `tests/test_p4_guards.py`, `tests/test_p5a_portal_adapter.py`, `tests/test_p5b_asset_api.py`, `tests/test_p5d_staff_and_erpnext_handoff.py` | فحوصات تحليل/JSON وحراسة مصدرية؛ لا تثبت وحدها سلوكاً على قاعدة بيانات Frappe حية |

### 2.2 فجوات مثبتة أو تحتاج تحققاً

- لا يوجد إثبات في المستودع على Bench أو Site أو قاعدة بيانات أو خادم Frappe/ERPNext حي.
- الربط الفعلي بين حساب المستخدم وInvestor Profile يحتاج إعداداً واختبار provisioning على موقع تجريبي.
- شجرة الملفات لا تعرض مجلد DocType خاصاً بـ `Investor Appointment` رغم وجود API يستخدمه؛ يجب حسم ذلك قبل اعتبار المواعيد قابلة للتشغيل.
- يجب التحقق من تعريف كل DocType وحقوله وملكية السجلات بعد التثبيت، وليس الاكتفاء بفحوصات JSON.
- لا توجد في خط الأساس اختبارات تكامل حية موثقة لتسجيل الدخول والجلسات وCSRF وعمليات CRUD وسيناريوهات عزل مستثمر عن آخر.
- لا يوجد تكامل ERPNext ينشئ معاملات مالية؛ الموجود إحالة مراجعة فقط، وهذا مقصود.
- استضافة الإنتاج ومزودها لم يُحسما. لا توجد موافقة إنتاج أو بيانات حقيقية.

---

## 3. خريطة المجالات: الملفات وواجهات API والبيانات والاختبارات

> أسماء الحقول أدناه تُذكر فقط حيث يؤكدها المصدر الحالي أو عقد API المراجع. الحقول الإضافية تُصمم في مهمة مستقلة ولا تُفترض هنا.

### 3.1 واجهة المستثمر والربط الخلفي

- **الملفات:** `index.html`, `frontend/egid-api-adapter.js`, `frontend/egid-v4-frappe-bridge.js`.
- **الواجهات المستعملة:** `egid.api.health.ping`, `egid.api.assets.list_published_assets`, `egid.api.owner_assets.list_my_assets`, `egid.api.owner_assets.create_my_asset`، وواجهات البوابة بحسب تفعيل الميزة.
- **البيانات:** إعداد `apiBaseUrl`، مفاتيح الميزات، حالة backend/demo، واستجابات API؛ لا تخزن أسراراً أو بيانات اعتماد في الواجهة.
- **المطلوب:** توثيق عقد كل استدعاء (المدخلات، المخرجات، الأخطاء، المصادقة)، اختبار CSRF والجلسات على نطاق Frappe، ومعالجة انقطاع backend دون الإيحاء بأن البيانات التجريبية محفوظة.
- **الاختبارات:** فحوصات adapter الحالية + اختبار متصفح على موقع تجريبي؛ تحقق من عدم إرسال طلبات كتابة عند demo mode، وعدم استبدال بيانات السوق التجريبية تلقائياً.
- **القبول:** V4 تعمل في demo mode دون backend، وعند إعداد backend الصحيح لا تتصل إلا بالواجهات المصرح بها وتعرض حالة الاتصال بوضوح.

### 3.2 الأصول الصناعية

- **الملفات:** `egid/industrial_marketplace/doctype/industrial_asset/industrial_asset.json`, `industrial_asset.py`, `industrial_asset.js`; `egid/api/assets.py`, `egid/api/owner_assets.py`, `egid/api/workflow.py`.
- **واجهات API:** `list_published_assets`, `list_my_assets`, `create_my_asset`, `transition_asset`.
- **حقول مؤكدة في API:** `asset_title`, `asset_type`, `governorate`, `industrial_zone`, `area_sqm`, `asking_price`, `currency`, `listing_status`, `owner_investor`.
- **قواعد قائمة:** القراءة العامة Published فقط وبحقول allowlist؛ إنشاء المالك يستنتج المالك من الجلسة ويبدأ Draft؛ لا يتحكم العميل في المالك أو الحالة.
- **المطلوب:** تثبيت مخطط الحالات والانتقالات والأدوار على Frappe؛ إضافة اختبارات سلوكية لرفض الانتقال غير المسموح، ومنع النشر قبل المراجعة، وعزل أصول الملاك.
- **الاختبارات:** `tests/test_p4_guards.py`, `tests/test_p5b_asset_api.py` + اختبارات integration على قاعدة بيانات.
- **القبول:** لا يظهر في الكتالوج العام إلا الأصل المنشور؛ ولا يستطيع المستثمر قراءة أو تعديل أصل مستثمر آخر أو نشر أصله بنفسه.

### 3.3 المستثمر والبوابة والوساطة والخدمات

- **الملفات:** `egid/investor_management/doctype/investor_profile/`, `egid/brokerage/doctype/brokerage_request/`, `egid/professional_services/doctype/professional_service_request/`, `egid/api/portal.py`.
- **واجهات API:** `get_my_portal`, `create_brokerage_request`, `create_professional_service_request`.
- **حقول مؤكدة في API:** ملف المستثمر: `investor_name`, `investor_type`, `primary_email`, `primary_phone`, `country`, `verification_status`, `profile_status`; طلب الوساطة: `industrial_asset`, `request_type`, `request_status`, `requested_at`; الخدمة: `service_category`, `request_status`, `description`.
- **قواعد قائمة:** تحديد المستثمر من جلسة المستخدم؛ طلب الوساطة لا يقبل إلا أصلاً Published؛ لا ينشئ طلب الخدمة مستنداً مالياً.
- **المطلوب:** إعداد دورة provisioning والتحقق من المستثمر، وتحديد مسؤوليات المراجعة والتعيين والتواصل، واختبار حالات التكرار والطلبات غير الصالحة.
- **الاختبارات:** `tests/test_p5a_portal_adapter.py` + اختبارات تكامل لعزل المستثمر وتدفقات الإنشاء والقراءة.
- **القبول:** لا يمكن تبديل هوية المستثمر عبر payload أو URL؛ كل طلب مرتبط بالملف المستنتج خادمياً، وتظهر للعميل بياناته المسموح بها فقط.

### 3.4 رحلة المستثمر

- **الملفات:** `egid/investor_journey/doctype/investor_journey/`, `egid/api/journey.py`.
- **واجهات API:** `get_my_journeys`, `transition_journey_stage`.
- **المراحل الحالية في المصدر:** Registration، Profile Verification، Needs Assessment، Opportunity Matching، Site Selection، Technical Review، Financial Review، Legal Review، Licensing، Contracting، Implementation، Operation Readiness، Completed.
- **قواعد قائمة:** الانتقال للموظفين ذوي الأدوار المحددة؛ خطوة واحدة فقط في كل انتقال؛ حفظ تاريخ المراحل والملاحظات مع المستخدم والتوقيت.
- **المطلوب:** اعتماد مصفوفة انتقالات وحالات التوقف/الاستئناف والتفويض؛ اختبار timeline غير المتسق والتزامن وسجل التدقيق.
- **الاختبارات:** إضافة `tests/test_journey_workflow.py` بعد تجهيز fixtures؛ اختبار كل انتقال وحالة رفض على موقع Frappe.
- **القبول:** لا يمكن تخطي مرحلة، ولا تعديل سجل الرحلة من مستثمر غير مالكها، ويكون التاريخ متسقاً وقابلاً للمراجعة.

### 3.5 المواعيد والزيارات

- **الملف الموجود:** `egid/api/appointments.py`.
- **واجهات API:** `get_my_appointments`, `request_appointment`.
- **حقول مستخدمة في API:** `investor`, `journey`, `appointment_type`, `preferred_start`, `preferred_end`, `appointment_status`, `confirmed_start`, `confirmed_end`, `location`, `meeting_url`, `requested_at`, `investor_notes`.
- **الفجوة:** لم يظهر DocType `Investor Appointment` في شجرة المصدر عند خط الأساس.
- **المطلوب:** إنشاء/اعتماد DocType وملفات Python/JSON/JS اللازمة، وتحديد حالات Requested/Confirmed/Rescheduled/Cancelled/Completed، وسياسة تعارض المواعيد والمنطقة الزمنية وصلاحيات تأكيد الموظف. لا تضف حقولاً أو حالات نهائية قبل اعتمادها.
- **الاختبارات:** `tests/test_appointments.py` تشمل ملكية الرحلة، نهاية بعد بداية، غياب أحد الحدين، حدود الملاحظات، صلاحيات التأكيد، والتعارض.
- **القبول:** تثبيت DocType بنجاح، طلب المستثمر يظهر له وحده، والموظف المخول فقط يستطيع تأكيد الموعد أو تغييره.

### 3.6 موظفو EGID والتدقيق والإحالة المالية

- **الملفات:** `egid/api/staff_dashboard.py`, `egid/audit.py`, `egid/api/finance_handoff.py`, `egid/investor_management/doctype/egid_audit_event/`, `egid/investor_management/doctype/egid_finance_handoff/`, `egid/permissions.py`, `egid/hooks.py`.
- **واجهات API:** `get_overview`, `get_audit_events`, `create_finance_handoff`, `list_finance_handoffs`.
- **قواعد قائمة:** لوحة الموظفين مجمعة؛ قراءة التدقيق والإحالة المالية مقيدة بـ EGID Manager؛ مصادر الإحالة المؤهلة هي Brokerage Request بحالة Won وProfessional Service Request بحالة Completed؛ الإحالة Pending Review ولا تنشئ Sales Invoice أو Journal Entry أو Payment Entry.
- **المطلوب:** اختبار الصلاحيات على مستوى DocType وAPI؛ تعريف مسؤول مراجعة الإحالة وحالاتها النهائية؛ وضع ضوابط منع التكرار وإدارة الربط المرجعي قبل أي تكامل محاسبي لاحق.
- **الاختبارات:** `tests/test_p5d_staff_and_erpnext_handoff.py` + اختبارات تكامل لصلاحيات Manager/Reviewer/Case Officer والمستخدم غير المخول.
- **القبول:** لا يقرأ التدقيق أو ينشئ الإحالة إلا الدور المخول؛ لا يحدث أي أثر مالي في ERPNext بمجرد إنشاء handoff.

### 3.7 وحدات مستقبلية

الخدمات القانونية والتراخيص، الهندسة والمقاولات، المحاسبة والضرائب، دراسات الجدوى، الخبراء، التعاون الخارجي، الترجمة، استضافة الوفود، واستخبارات السوق: تبقى **Planned** حتى يكتمل لكل وحدة: مالك مجال، حالات استخدام، DocTypes، مصفوفة صلاحيات، API contract، سياسة ملفات، سير عمل، واختبارات قبول. لا تُنشأ هياكل بيانات تخمينية لمجرد ملء الشجرة.

---

## 4. خطة التنفيذ حسب الأولوية

### المرحلة A — إغلاق خط الأساس وإثبات التثبيت (P0/P1/P2)

**المهام**
- [ ] تثبيت SHA الفرع ونسخ التطبيقات والاعتماديات في سجل بناء قابل للتكرار.
- [ ] مراجعة `docs/P2-VERSION-BASELINE.md` والتأكد من إمكانية تثبيت الإصدارات المعلنة معاً؛ لا تعتبر pins اعتماداً ناجحاً قبل التجربة.
- [ ] اختيار VM محلية أو مؤقتة معزولة للاختبار فقط؛ لا اختيار استضافة إنتاج الآن.
- [ ] تجهيز Debian 13+ أو Ubuntu 24.04+ ومتطلبات Python/Node/MariaDB/Redis/Yarn حسب baseline.
- [ ] إنشاء Bench v16 وموقع disposable، تثبيت Frappe ثم ERPNext ثم EGID، وتشغيل migrate.
- [ ] التحقق من `list-apps` ونسخ الإصدارات وhealth ping وسجل الأخطاء.
- [x] تصحيح runbook: تم توحيد أمر جلب EGID على الفرع `codex/egid3-phase3-foundation`، واستبدال placeholder اسم الموقع بقيمة اختبار صريحة `egid-test.local`، وتأكيد اسم الحزمة `egid` من ملفات تعريف المشروع. Commit التصحيح: `7667058d972feb24e82e832391d495702b39cd30`.
- [ ] تسجيل نتيجة التثبيت وأي تعارضات في `docs/P2-INSTALLATION-EVIDENCE.md` (ملف جديد).

**مخرجات المرحلة:** موقع اختبار قابل لإعادة الإنشاء، سجل نسخ، تقرير تثبيت، smoke test ناجح.

**بوابة الخروج:** تثبيت Frappe v16.65.0 وERPNext v16.63.0 وEGID على الموقع نفسه، أو توثيق سبب فشل التوافق وإيقاف التقدم إلى أن يحل.

### المرحلة B — الهوية والصلاحيات (P3)

**المهام**
- [ ] مراجعة `docs/P3-IDENTITY-AND-ACCESS.md` و`docs/P3-SECURITY-TEST-PLAN.md`.
- [ ] إنشاء مستخدمين اصطناعيين بأدوار Investor وBroker وCase Officer وReviewer وManager وSystem Manager.
- [ ] إعداد ربط Investor Profile.user من إجراء provisioning موثق ومقيد؛ لا يتم عبر إدخال المستثمر لمعرف آخر.
- [ ] اختبار صلاحيات القراءة/الإنشاء/التعديل/الحذف لكل DocType.
- [ ] اختبار الاستعلامات المقيدة عبر Desk وAPI وعمليات التصدير/التقارير حيث تنطبق.
- [ ] اختبار cross-investor isolation وGuest denial وdefault deny.
- [ ] معالجة أي اختلاف بين `permission_query_conditions` و`has_permission` وصلاحيات DocType المعلنة.

**مخرجات المرحلة:** مصفوفة أدوار معتمدة، provisioning runbook، تقرير authorization.

**بوابة الخروج:** لا يستطيع مستخدم الوصول إلى سجل مستثمر آخر بتغيير الاسم أو المعرف أو endpoint؛ وتثبت جميع الصلاحيات في الخادم.

### المرحلة C — الأصول الصناعية ودورة المراجعة (P4 + P5-B)

**المهام**
- [ ] تثبيت DocType Industrial Asset ومراجعة الحقول والـ options والـ mandatory fields.
- [ ] اختبار إنشاء Draft بواسطة المالك ورفض هوية/حالة مزورة في payload.
- [ ] اختبار تقديم الأصل للمراجعة ثم Approved ثم Published وفق الانتقالات المعتمدة.
- [ ] اختبار منع النشر المباشر من المستثمر ومنع إظهار Draft/Pending Review في API العام.
- [ ] اختبار pagination والحد الأقصى للصفحات وحقول العرض العامة.
- [ ] اختبار ربط الواجهة بالـ adapter في backend mode مع إبقاء demo fallback آمناً.

**مخرجات المرحلة:** دورة أصل كاملة على موقع الاختبار، مع تقرير صلاحيات وواجهة.

**بوابة الخروج:** لا يوجد تجاوز لدورة المراجعة، ولا تسريب لحقول المالك أو الملاحظات الداخلية.

### المرحلة D — طلبات المستثمر والرحلة والمواعيد (P5-A/P5-C)

**المهام**
- [ ] تثبيت Investor Profile وBrokerage Request وProfessional Service Request.
- [ ] اختبار البوابة الشخصية والطلبات مع جلسة مستثمر حقيقية اصطناعية.
- [ ] استكمال/إصلاح DocType Investor Appointment وربطه بالـ API الحالي.
- [ ] اعتماد سياسة المنطقة الزمنية والتعارض والتأكيد والإلغاء.
- [ ] اختبار مراحل الرحلة وسجلها وملاحظاتها وصلاحيات موظفي EGID.
- [ ] إضافة اختبارات تكامل فعلية لاختلاف المستثمر والموظف والضيف.
- [ ] التحقق من أن الخدمات لا تنشئ أي مستند مالي أو تكليف قانوني تلقائي.

**مخرجات المرحلة:** رحلة مستثمر متكاملة من الحساب إلى الطلب والموعد والمتابعة.

**بوابة الخروج:** كل سجل يخص المستثمر الصحيح؛ وكل انتقال أو تأكيد يتم بواسطة دور مخول ويظهر في السجل.

### المرحلة E — الموظفون والتدقيق والإحالة المالية (P5-D)

**المهام**
- [ ] التحقق من مؤشرات لوحة الموظفين على بيانات اختبار معروفة.
- [ ] اختبار أن لوحة الملخص لا تعرض بيانات شخصية غير لازمة.
- [ ] اختبار إنشاء Audit Event من الخادم مع actor/timestamp غير قابلين للتزوير من العميل.
- [ ] اختبار قائمة التدقيق مع EGID Manager ورفض Case Officer/Reviewer/Investor.
- [ ] اختبار إحالة مصادر Won/Completed فقط ومنع المصادر غير المؤهلة.
- [ ] اختبار منع إنشاء handoff مكرر لنفس المصدر وفق السياسة التي تعتمد.
- [ ] التحقق من عدم إنشاء مستند ERPNext مالي وعدم تعديل حسابات أو أرصدة.

**مخرجات المرحلة:** طابور إحالات قابل للمراجعة مع سجل تدقيق وصلاحيات موثقة.

**بوابة الخروج:** لا أثر مالي غير معتمد، وكل إحالة قابلة للتتبع والمراجعة.

### المرحلة F — تكامل ERPNext التشغيلي (P7 لاحقاً)

لا تبدأ قبل نجاح المراحل السابقة واعتماد نموذج المحاسبة.

- [ ] اعتماد مالك البيانات لكل كيان: EGID أم ERPNext.
- [ ] تحديد مستندات ERPNext المطلوبة فعلاً، والحقول الإلزامية، ومركز التكلفة، الشركة، العملة، الضرائب، الحسابات، صلاحيات الاعتماد.
- [ ] تصميم adapter مستقل مع idempotency key وسجل request/response ومطابقة مرجعية.
- [ ] تحديد فصل الواجبات: منشئ الإحالة، مراجعها، معتمد المستند المالي.
- [ ] بناء sandbox tests على ERPNext؛ لا تستخدم بيانات أو حسابات إنتاج.
- [ ] تنفيذ reconciliation واختبارات التكرار والفشل وإعادة المحاولة.
- [ ] لا تسمح بإنشاء مستند مالي إلا بعد موافقة بشرية صريحة وفق الصلاحيات المعتمدة.

**بوابة الخروج:** سيناريو مالي تجريبي موثق من البداية للنهاية مع مطابقة ومراجعة بشرية.

### المرحلة G — الأمن وUAT والاستعداد للإنتاج (P9/P10)

- [ ] إغلاق `docs/SECURITY-GATES.md` و`docs/PRE-HOSTING-VALIDATION-AND-UAT.md`.
- [ ] فحص التبعيات وSAST وSecrets scanning.
- [ ] اختبارات IDOR وCSRF وXSS وrate limiting ورفع الملفات (إذا أجيز) وعزل المستأجر/المستثمر.
- [ ] اختبار النسخ الاحتياطي والاستعادة من نسخة فعلية.
- [ ] اعتماد TLS وDNS والاستضافة وموقع البيانات وسياسة الاحتفاظ والحذف.
- [ ] اختبار ضغط مناسب لحجم استخدام متوقع بعد قياسه، لا افتراض أرقام غير معتمدة.
- [ ] تنفيذ UAT بسيناريوهات مكتوبة ومستخدمين اصطناعيين وتوقيع مالك العمل.
- [ ] مراجعة خطة rollback ومراقبة الأخطاء والاستجابة للحوادث.
- [ ] اعتماد Go/No-Go منفصل قبل نقل أي بيانات حقيقية.

---

## 5. مصفوفة الاختبارات المطلوبة

| الرمز | نطاق الاختبار | النوع | دليل النجاح |
|---|---|---|---|
| T-SETUP | تثبيت Frappe/ERPNext/EGID وmigrate | Integration | سجل أوامر ونسخ وإتمام دون خطأ |
| T-AUTH | الأدوار وربط المستثمر وعزل السجلات | Integration/Security | حالات سماح/رفض لكل دور |
| T-ASSET | إنشاء الأصل وانتقالاته والكتالوج العام | Integration/API | انتقالات صحيحة ورفض غير المصرح |
| T-PORTAL | البوابة والوساطة والخدمات | API/Browser | هوية مشتقة من الجلسة وعدم تسريب |
| T-JOURNEY | تسلسل المراحل وسجل التاريخ | Integration | لا تخطي مراحل ولا timeline غير متسق |
| T-APPT | DocType المواعيد والتعارض والتأكيد | Integration | DocType مثبت وسيناريوهات المواعيد ناجحة |
| T-AUDIT | actor/timestamp والصلاحيات | Security/Integration | سجل خادمي غير قابل للتزوير |
| T-FIN | الإحالة ومنع الآثار المالية | Integration | handoff فقط ولا مستند مالي تلقائي |
| T-UI | V4 على 390/768/1440px والـ flows | Browser/Responsive | لا overflow أفقي أو تعطل وظيفي |
| T-OPS | backup/restore/logging/monitoring | Operations | استعادة مثبتة وإجراءات تشغيل معتمدة |
| T-UAT | سيناريوهات العمل من طرف إلى طرف | Acceptance | توقيع مالك العمل وإغلاق العيوب الحرجة |

### قاعدة جودة الاختبار

الاختبارات المصدرية الحالية تبقى مهمة كحواجز سريعة، لكنها لا تستبدل اختبارات Frappe integration التي تنشئ المستندات وتستخدم الجلسات وقاعدة البيانات وصلاحيات الأدوار. يجب ألا يوصف أي نطاق بأنه "اجتاز" إلا مع إرفاق نتيجة تشغيل مؤرخة ونسخة commit وبيئة الاختبار.

---

## 6. Definition of Done موحد

لا تغلق أي مهمة إلا عند تحقق جميع البنود المنطبقة:

- [ ] المتطلبات وسيناريوهات الاستخدام محددة.
- [ ] DocType والحقول والخيارات والعلاقات موثقة ومهاجرة.
- [ ] API contract موثق (auth, inputs, outputs, errors, limits).
- [ ] الصلاحيات مطبقة خادمياً ومختبرة بحالات السماح والرفض.
- [ ] التحقق من المدخلات والحدود وعمليات التكرار مكتمل.
- [ ] audit trail موجود للعمليات الحساسة.
- [ ] اختبارات unit/integration/API/UI المناسبة ناجحة.
- [ ] لا توجد أسرار أو بيانات حقيقية في fixtures أو السجلات.
- [ ] التوثيق وREADME وسجل التغييرات محدثة.
- [ ] لا توجد ادعاءات تشغيل أو نشر لم يتم التحقق منها.

---

## 7. ترتيب التنفيذ المقترح الآن

1. **أولاً:** إثبات تثبيت Frappe/ERPNext/EGID على بيئة مؤقتة معزولة؛ هذه هي البوابة التي تمنع التحقق الحقيقي من بقية الوحدات.
2. **ثانياً:** إغلاق الهوية والصلاحيات عملياً، خصوصاً provisioning وربط Investor Profile بالمستخدم وعزل السجلات.
3. **ثالثاً:** استكمال DocType المواعيد الذي تستدعيه API، ثم اختبار الرحلة والطلبات.
4. **رابعاً:** اختبار دورة الأصل والواجهة على backend تجريبي، مع معالجة ملاحظة العرض المحمول السابقة كمسار UI مستقل.
5. **خامساً:** اختبارات التدقيق والإحالة المالية، ثم دراسة تكامل ERPNext بعد اعتماد السياسة المحاسبية.
6. **أخيراً:** الأمن وUAT والنسخ والاستعادة ثم قرار الاستضافة والإنتاج.

**لا نبدأ بإنشاء وحدات مستقبلية أو تكامل مالي تلقائي قبل اجتياز هذه البوابات.**

---

## 8. سجل القرارات المفتوحة

| القرار | الحالة المطلوبة | أثر التأجيل |
|---|---|---|
| بيئة الاختبار الأولى | اختيار VM محلية أو مؤقتة معزولة | يمنع إثبات التثبيت |
| توافق إصدارات Frappe/ERPNext/Python | إثبات عملي على النسخ المحددة | يمنع اعتماد خط الأساس |
| provisioning وربط المستثمر | اعتماد إجراء إداري آمن | يمنع فتح بوابة المستثمر الحقيقية |
| DocType المواعيد | اعتماد الحقول والحالات والصلاحيات | API المواعيد غير مكتملة تشغيلياً |
| سياسة تعارض المواعيد | اعتماد timezone/availability/overlap | يمنع التأكيد الآلي أو الحجز النهائي |
| منع handoff المكرر | تحديد uniqueness/idempotency | خطر ازدواج المراجعات |
| تكامل ERPNext المالي | اعتماد دورة محاسبية وفصل واجبات | يبقى handoff للمراجعة فقط |
| رفع الملفات | سياسة خصوصية وفحص وعزل واحتفاظ | يظل معطلاً |
| الاستضافة والإنتاج | قرار بعد التثبيت وUAT والأمن | يمنع نشر إنتاجي |

---

## 9. المراجع داخل المستودع

- [EGID Master Architecture](EGID-MASTER-ARCHITECTURE.md)
- [ADR-0002 Frappe/ERPNext Hybrid](ADR-0002-frappe-erpnext-hybrid.md)
- [API Contract P1](API-CONTRACT-P1.md)
- [P1 Setup Runbook](P1-SETUP-RUNBOOK.md)
- [P2 Environment Checklist](P2-ENVIRONMENT-CHECKLIST.md)
- [P2 Version Baseline](P2-VERSION-BASELINE.md)
- [P3 Identity and Access](P3-IDENTITY-AND-ACCESS.md)
- [P3 Security Test Plan](P3-SECURITY-TEST-PLAN.md)
- [P4 Asset Workflow](P4-ASSET-WORKFLOW-AND-PUBLIC-API.md)
- [P5-A Portal Adapter](P5-A-API-ADAPTER-AND-PORTAL.md)
- [P5-B Asset API and V4 Bridge](P5-B-ASSET-API-AND-V4-BRIDGE.md)
- [P5-D Staff, Audit and ERPNext Handoff](P5-D-STAFF-AUDIT-AND-ERPNEXT-HANDOFF.md)
- [Pre-hosting Validation and UAT](PRE-HOSTING-VALIDATION-AND-UAT.md)
- [Security Gates](SECURITY-GATES.md)

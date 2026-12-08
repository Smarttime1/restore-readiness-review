PRODUCT = {'slug': 'restore-readiness-review',
 'name': 'Restore Readiness Review',
 'pitch_ar': 'لفريق النسخ الاحتياطي: يفصل وجود نسخة حديثة عن نجاح تجربة الاستعادة ويرتب الأصول '
             'اللي تستدعي متابعة قبل وقوع حادثة.',
 'mission_ar': 'قبل تمرين استمرارية الخدمات، عندك أصلان وجرد بتاريخ محدد. حدّد الأصل الذي لا يكفي '
               'إعادة النسخ له وحدها.',
 'interpret_ar': 'الأصل 1 تجاوز عمر النسخة المقبول حسب هدف الاستعادة، وفشل في آخر تجربة استعادة '
                 'مسجلة. الأصل 2 ضمن الحدود في هذه العينة.',
 'next_ar': 'افتح متابعة للأصل 1 لإعادة النسخ والتحقق من استعادتها في بيئة منفصلة.',
 'limit_ar': 'لا يصل لمخزن النسخ ولا يستعيد بيانات؛ يراجع الأوقات ونتيجة التمرين كما تسجلت في '
             'الجرد.',
 'target': 'high',
 'group': 'operations',
 'group_ar': 'تشغيل واستجابة أمنية',
 'format_ar': 'JSON: as_of، assets (rpo_hours، last_success، restore_test، restore_due_days '
              'اختياري).',
 'example': 'examples/backup.json',
 'command': 'backup-health',
 'view_title': 'جاهزية الاستعادة في وقت المرجع',
 'view_metrics': [['assets', 'أصول بالجرد'], ['as_of', 'وقت المرجع UTC']]}

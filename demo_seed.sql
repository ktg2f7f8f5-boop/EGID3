-- Demo-only module states. Synthetic data only.
INSERT INTO platform_modules(module_key, display_name_ar, display_name_en, state) VALUES
('industrial_real_estate','العقارات الصناعية','Industrial Real Estate','under_test'),
('licensing_compliance','التراخيص والامتثال','Licensing & Compliance','planned'),
('engineering_projects','الهندسة والمشروعات','Engineering & Projects','planned'),
('finance_tax','المالية والضرائب','Finance & Tax','planned'),
('experts_consulting','الخبراء والاستشارات','Experts & Consulting','planned'),
('feasibility_investment','دراسات الجدوى والاستثمار','Feasibility & Investment','planned'),
('market_intelligence','استخبارات السوق','Market Intelligence','under_test'),
('translation_glossary','الترجمة والقواميس','Translation & Glossary','under_test'),
('company_services','خدمات الشركات','Company Services','planned'),
('external_offices','المكاتب الخارجية','External Offices','planned')
ON CONFLICT (module_key) DO NOTHING;

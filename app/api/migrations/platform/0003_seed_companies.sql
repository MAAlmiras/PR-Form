-- The eight group companies with their document codes (D-83, D-105), and their first settings.
-- Every company starts with the Almiras colours and IBM Plex Sans Arabic (D-84). Lizam's details from D-50.

INSERT INTO company (code, kind, name_en, name_ar, short_name_en, short_name_ar) VALUES
  ('AM', 'group',      'Almiras Holding Company',                          'شركة المراس القابضة',                        'Almiras', 'المراس'),
  ('EL', 'subsidiary', 'Elana Investment Company',                         'شركة إلانة للاستثمار',                       'Elana',   'إلانة'),
  ('ZE', 'subsidiary', 'Eng. Mohammed Salah Alzamil Consultation Company', 'شركة محمد صالح الزامل للاستشارات الهندسية', 'MSZ',     'المكتب الهندسي'),
  ('LZ', 'subsidiary', 'Lizam Construction Company',                       'شركة لزام للمقاولات',                        'Lizam',   'لزام'),
  ('LF', 'subsidiary', 'Palm Fiber Industrial Company',                    'شركة عسبان النخيل',                          'Leafan',  'ليفان'),
  ('SJ', 'subsidiary', 'Saj Alrakaya Company',                             'شركة ساج الركايا',                           'Saj',     'ساج'),
  ('LD', 'subsidiary', 'Tadweer Alladain Industrial Company',              'شركة تدوير اللدائن',                         'Lidan',   'لدان'),
  ('SH', 'subsidiary', 'The Unknown Thing Company',                        'شركة الشيء المجهول',                         'Sheen',   'شين');

INSERT INTO company_settings (company_id, version, legal_name_en, legal_name_ar, color_primary, color_accent, color_tint, color_text_accent, document_font, header_layout)
SELECT id, 1, name_en, name_ar, '#0b2a3c', '#df5323', '#ffeee8', '#9b3317', 'IBM Plex Sans Arabic', 'bilingual-centre-logo'
FROM company;

INSERT INTO company_settings (company_id, version, legal_name_en, legal_name_ar, cr_number, address_en, address_ar,
                              color_primary, color_accent, color_tint, color_text_accent, document_font, header_layout)
SELECT id, 2, 'Lizam Construction Company', 'شركة لزام للمقاولات', '7014884485',
       '7547 Prince Sultan Street, Jeddah', '7547 شارع الأمير سلطان، جدة',
       '#0b2a3c', '#df5323', '#ffeee8', '#9b3317', 'IBM Plex Sans Arabic', 'bilingual-centre-logo'
FROM company WHERE code = 'LZ';

-- Function mailboxes (D-89, D-92, D-103), changeable by the super admin as a new version.
INSERT INTO platform_setting (key, version, value) VALUES
  ('mailboxes', 1, '{"erp": "erp@almiras.com", "pr": "pr@almiras.com", "store": "store@almiras.com"}');

{
    'name': 'Đối chiếu chấm công',
    'summary': 'Quản lý hồ sơ thẻ và đối chiếu chấm công theo ca',
    'version': '20.0.1.0.0',
    'category': 'Human Resources/Attendances',
    'author': 'Đại Nam University',
    'license': 'LGPL-3',
    'depends': ['hr', 'hr_attendance', 'resource', 'hr_holidays'],
    'data': [
        'security/groups.xml',
        'security/ir.access.csv',
        'views/badge_views.xml',
        'views/shift_views.xml',
        'views/menu.xml',
    ],
    'demo': [
        'demo/employee_data.xml',
        'demo/shift_data.xml',
    ],
    'application': True,
    'installable': True,
}


{
    'name': 'Pensilia Telegram Notify',
    'version': '14.0.1.1.0',
    'summary': 'Quản lý thông báo Telegram từ Odoo',
    'category': 'Tools',
    'author': 'Pensilia',
    'depends': ['base', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'views/telegram_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'pensilia_telegram/static/src/css/telegram.css',
        ],
    },
    'installable': True,
    'application': False,

}
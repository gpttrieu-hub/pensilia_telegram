from odoo import models, fields

class TelegramRecipient(models.Model):
    _name = 'telegram.recipient'
    _description = 'Người nhận Telegram'
    _rec_name = 'display_name'

    display_name = fields.Char(string='Tên hiển thị', required=True)
    type = fields.Selection([
        ('user', 'Cá nhân'),
        ('group', 'Nhóm'),
    ], string='Loại', required=True, default='user')
    user_id = fields.Many2one('res.users', string='User Odoo')
    chat_id = fields.Char(string='Telegram Chat ID', required=True)
    note = fields.Char(string='Ghi chú')
    active = fields.Boolean(string='Đang hoạt động', default=True)

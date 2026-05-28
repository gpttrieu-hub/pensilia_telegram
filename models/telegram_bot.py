from odoo import models, fields


class TelegramBot(models.Model):
    _name = 'telegram.bot'
    _description = 'Telegram Bot'
    _rec_name = 'name'

    name = fields.Char(string='Tên bot', required=True)
    bot_token = fields.Char(string='Bot Token', required=True)
    active = fields.Boolean(string='Đang hoạt động', default=True)
    note = fields.Text(string='Ghi chú')
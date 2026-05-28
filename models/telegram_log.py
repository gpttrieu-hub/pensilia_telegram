from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class TelegramSendLog(models.Model):
    _name = 'telegram.send.log'
    _description = 'Telegram Send Log'
    _order = 'create_date desc'
    _rec_name = 'event_code'

    event_code = fields.Char(string='Mã sự kiện')
    rule_id = fields.Many2one(
        'telegram.notification.rule',
        string='Rule',
        ondelete='set null',
    )
    recipient_name = fields.Char(string='Người nhận')
    chat_id = fields.Char(string='Chat ID')
    message = fields.Text(string='Nội dung đã gửi')
    state = fields.Selection([
        ('sent', 'Đã gửi'),
        ('failed', 'Lỗi'),
    ], string='Trạng thái', default='sent')
    error_message = fields.Text(string='Lỗi')
    related_model = fields.Char(string='Model')
    related_res_id = fields.Integer(string='Record ID')

    @api.model
    def cron_cleanup_old_logs(self):
        """Cron tự xóa log cũ theo số ngày cấu hình"""
        days = int(
            self.env['ir.config_parameter'].sudo().get_param(
                'telegram.log.retention.days', default=30
            )
        )
        if days <= 0:
            return

        from datetime import datetime, timedelta
        cutoff = datetime.now() - timedelta(days=days)

        old_logs = self.sudo().search([
            ('create_date', '<', cutoff),
        ])
        count = len(old_logs)
        old_logs.unlink()
        _logger.info(
            "Telegram log cleanup: deleted %d records older than %d days",
            count, days
        )

        bot_id = fields.Many2one(
    'telegram.bot',
    string='Bot đã dùng',
    ondelete='set null',
)
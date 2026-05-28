from odoo import models, fields, api
from odoo.exceptions import UserError


class TelegramNotificationRule(models.Model):
    _name = 'telegram.notification.rule'
    _description = 'Telegram Notification Rule'
    _rec_name = 'name'

    name = fields.Char(string='Tên rule', required=True)
    event_code = fields.Char(string='Mã sự kiện', required=True)
    model_id = fields.Many2one('ir.model', string='Model áp dụng')
    bot_id = fields.Many2one('telegram.bot', string='Bot sử dụng')
    active = fields.Boolean(string='Đang hoạt động', default=True)

    send_to_approver = fields.Boolean(string='Gửi cho người duyệt')
    send_to_requester = fields.Boolean(string='Gửi cho người tạo')

    recipient_ids = fields.Many2many(
        'telegram.recipient',
        string='Người/Nhóm nhận cố định',
    )

    message_template = fields.Text(
        string='Nội dung tin nhắn',
        required=True,
        help='Dùng {ten}, {nguoi_tao}, {link} làm biến động'
    )
    note = fields.Text(string='Ghi chú')

    automation_id = fields.Many2one(
        'base.automation',
        string='Automated Action',
        ondelete='set null',
    )

    def action_create_automation(self):
        """Tự động tạo Automated Action cho rule này"""
        self.ensure_one()
        if not self.model_id:
            raise UserError('Vui lòng chọn Model trước khi tạo Automation.')

        automation = self.env['base.automation'].create({
            'name': 'Telegram: {}'.format(self.name),
            'model_id': self.model_id.id,
            'state': 'code',
            'code': "env['telegram.service'].process_event('{}', record)".format(
                self.event_code
            ),
            'active': True,
        })
        self.automation_id = automation
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'base.automation',
            'res_id': automation.id,
            'view_mode': 'form',
        }

    def action_view_automation(self):
        """Mở Automated Action liên kết"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'base.automation',
            'res_id': self.automation_id.id,
            'view_mode': 'form',
        }
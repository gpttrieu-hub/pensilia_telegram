import requests
import logging

from odoo import models, api

_logger = logging.getLogger(__name__)


class TelegramService(models.AbstractModel):
    _name = 'telegram.service'
    _description = 'Telegram Service'

    @api.model
    def send_message(self, chat_id, message, bot, rule=None,
                     recipient_name='', related_model='', related_res_id=0):
        state = 'sent'
        error_message = ''

        try:
            if not bot or not bot.bot_token:
                _logger.warning("Telegram: Bot chua co token")
                state = 'failed'
                error_message = 'Bot chưa có token'
            else:
                resp = requests.post(
                    "https://api.telegram.org/bot{}/sendMessage".format(
                        bot.bot_token
                    ),
                    json={
                        "chat_id": chat_id,
                        "text": message,
                        "parse_mode": "HTML",
                        "disable_web_page_preview": False,
                    },
                    timeout=10,
                )
                if resp.status_code != 200:
                    state = 'failed'
                    error_message = resp.text
                _logger.info(
                    "Telegram [%s] sent to %s: status %s",
                    bot.name, chat_id, resp.status_code
                )

        except Exception as e:
            _logger.exception("Telegram send_message error: %s", str(e))
            state = 'failed'
            error_message = str(e)

        self.env['telegram.send.log'].sudo().create({
            'event_code': rule.event_code if rule else '',
            'rule_id': rule.id if rule else False,
            'bot_id': bot.id if bot else False,
            'recipient_name': recipient_name,
            'chat_id': chat_id,
            'message': message,
            'state': state,
            'error_message': error_message,
            'related_model': related_model,
            'related_res_id': related_res_id,
        })

        return state == 'sent'

    @api.model
    def process_event(self, event_code, record):
        try:
            rule = self.env['telegram.notification.rule'].sudo().search([
                ('event_code', '=', event_code),
                ('active', '=', True),
            ], limit=1)

            if not rule:
                _logger.info("Telegram: Khong co rule cho %s", event_code)
                return False

            if not rule.bot_id:
                _logger.warning("Telegram: Rule %s chua gan bot", event_code)
                return False

            base_url = self.env['ir.config_parameter'].sudo().get_param(
                'web.base.url'
            )
            link = "{}/web#id={}&model={}&view_type=form".format(
                base_url, record.id, record._name
            )

            ten = getattr(record, 'name', '') or ''
            nguoi_tao = ''
            if hasattr(record, 'request_owner_id') and record.request_owner_id:
                nguoi_tao = record.request_owner_id.name
            elif hasattr(record, 'create_uid') and record.create_uid:
                nguoi_tao = record.create_uid.name

            message = rule.message_template.format(
                ten=ten,
                nguoi_tao=nguoi_tao,
                link=link,
            )

            recipients = []

            for r in rule.recipient_ids:
                if r.active and r.chat_id:
                    recipients.append((r.chat_id, r.display_name))

            if rule.send_to_approver:
                for approver in getattr(record, 'approver_ids', []):
                    user = getattr(approver, 'user_id', None)
                    if not user:
                        continue
                    rec = self.env['telegram.recipient'].sudo().search([
                        ('user_id', '=', user.id),
                        ('active', '=', True),
                    ], limit=1)
                    if rec:
                        recipients.append((rec.chat_id, rec.display_name))

            if rule.send_to_requester:
                owner = getattr(record, 'request_owner_id', None) \
                        or getattr(record, 'create_uid', None)
                if owner:
                    rec = self.env['telegram.recipient'].sudo().search([
                        ('user_id', '=', owner.id),
                        ('active', '=', True),
                    ], limit=1)
                    if rec:
                        recipients.append((rec.chat_id, rec.display_name))

            seen = set()
            for chat_id, name in recipients:
                if chat_id in seen:
                    continue
                seen.add(chat_id)
                self.send_message(
                    chat_id=chat_id,
                    message=message,
                    bot=rule.bot_id,
                    rule=rule,
                    recipient_name=name,
                    related_model=record._name,
                    related_res_id=record.id,
                )

            return True

        except Exception as e:
            _logger.exception("Telegram process_event error: %s", str(e))
            return False
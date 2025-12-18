# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models

class AIAgentSource(models.Model):
    _inherit = 'ai.agent.source'

    agent_id = fields.Many2one(ondelete='cascade')
